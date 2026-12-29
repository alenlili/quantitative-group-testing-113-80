"""Exact replay of the construction on compressed families of labelled components.

A graph is a sorted tuple of edges (left >= 0, right < 0). A state is a
Counter of (mark, graph), with mark 0 for ordinary and 1,2 for I,II.
Counts denote mutually vertex-disjoint copies. Vertices are locally
renumbered after each reply. Queries are sets, not predicted edge counts.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from math import isqrt

EDGE = ((0, -1),)
EMPTY = frozenset()


def size(h):
    """floor((4+2 sqrt(3^h/2^h))^2) by integer arithmetic."""
    x, y = 3**h, 2**h
    return (16*y + 4*x + isqrt(256*x*y)) // y


def mass(state):
    return sum(len(g)*n for (_, g), n in state.items())


def potential(state):
    return sum(len(g)*(len(g)-1)*n for (_, g), n in state.items())


def components(edges):
    """Partition by actual connectivity, then relabel the shores separately."""
    adj = defaultdict(set)
    for u, v in edges:
        adj[u].add(v)
        adj[v].add(u)
    todo = set(adj)
    while todo:
        stack = [min(todo)]
        seen = set()
        while stack:
            v = stack.pop()
            if v not in seen:
                seen.add(v)
                stack.extend(adj[v]-seen)
        todo -= seen
        left = sorted(v for v in seen if v >= 0)
        right = sorted((v for v in seen if v < 0), reverse=True)
        index = {v: -1-i for i, v in enumerate(right)}
        yield tuple(sorted((i, index[v]) for i, u in enumerate(left) for v in adj[u]))


@lru_cache(maxsize=8192)
def parts(g):
    left, right = map(frozenset, zip(*g))
    return left, right, left | right, Counter(v for pair in g for v in pair)


@lru_cache(maxsize=16384)
def replies(g, query):
    assert query <= parts(g)[2]
    buckets = [[], [], []]
    for u, v in g:
        buckets[(u in query)+(v in query)].append((u, v))
    return tuple(Counter(components(b)) for b in buckets)


@lru_cache(maxsize=8192)
def mark(g):
    left, right, vertices, deg = parts(g)
    u, v = g[0]
    side = left
    if deg[v] > deg[u]:
        u, v = v, u
        side = right
    return u, v, deg[u], deg[v], side, vertices


def isolate(g, reply):
    u, v, _, _, side, vertices = mark(g)
    both = frozenset((u, v))
    return (vertices-both, side ^ both, both)[reply]


def whole(g, reply):
    left, _, vertices, _ = parts(g)
    return (EMPTY, left, vertices)[reply]


def bracket(g, target):
    """Two subsets on one fixed side, as in Lemma 2. Endpoints may coincide."""
    left, right, _, deg = parts(g)
    limit = isqrt(len(g))
    side = max((left, right), key=lambda s: sum(deg[i] for i in s if deg[i] <= limit))
    remaining = len(g)
    chosen = set()
    order = sorted(side, key=lambda v: (deg[v], v))
    while order:
        v = order.pop()
        d = deg[v]
        remaining -= d
        assert d <= remaining+limit
        if target <= remaining:
            continue
        if target >= d:
            target -= d
            chosen.add(v)
        else:
            return frozenset(chosen.union(order)), frozenset(chosen | {v}), side
    assert target == 0
    return frozenset(chosen), frozenset(chosen), side


def degree_sum(g, subset):
    return sum(parts(g)[3][v] for v in subset)


@lru_cache(maxsize=8192)
def half(g):
    a = len(g)
    lo, hi, side = bracket(g, Fraction(a, 2))
    best = min((lo, hi), key=lambda s: abs(2*degree_sum(g, s)-a))
    if 2*degree_sum(g, best) > a:
        best = side-best
    p = degree_sum(g, best)
    assert 2*p <= a and (a-2*p)**2 <= a
    return p, best, side-best


def take(pool, n):
    """Remove n copies regardless of shape, without expanding multiplicities."""
    out = Counter()
    for obj in list(pool):
        if not n:
            break
        used = min(n, pool[obj])
        out[obj] += used
        pool[obj] -= used
        n -= used
        if not pool[obj]:
            del pool[obj]
    assert n == 0
    return out


def groups(pool, key, width, limit):
    """Group by a scalar or tuple; remove only the groups actually used."""
    buckets = defaultdict(Counter)
    for obj, n in pool.items():
        buckets[key(obj)][obj] += n
    for value, bucket in buckets.items():
        budget = limit(value)
        for obj in list(bucket):
            if not budget:
                break
            n = min(budget, bucket[obj]//width)
            if n:
                bucket[obj] -= n*width
                pool[obj] -= n*width
                budget -= n
                yield (obj,)*width, n
        # At most width-1 copies per type remain unless the budget ran out.
        if budget:
            for _ in range(min(budget, sum(bucket.values())//width)):
                batch = take(bucket, width)
                pool.subtract(batch)
                yield tuple(batch.elements()), 1
    for obj in list(pool):
        if not pool[obj]:
            del pool[obj]


class Query:
    """Accumulate an actual set of selected vertices on each copy."""
    def __init__(self):
        self.plan = Counter()
        self.totals = [0, 0, 0]

    def add(self, g, chosen, n, tag=0):
        if n:
            assert n > 0
            self.plan[tag, g, chosen] += n
            for i, row in enumerate(replies(g, chosen)):
                self.totals[i] += n*sum(len(h)*m for h, m in row.items())

    def replay(self, state, bound=None):
        used = Counter()
        out = [Counter() for _ in range(3)]
        for (tag, g, chosen), n in self.plan.items():
            used[tag, g] += n
            for i, row in enumerate(replies(g, chosen)):
                for h, count in row.items():
                    new_tag = tag+1 if bound is not None and len(h) > bound else 0
                    out[i][new_tag, h] += n*count
        assert used == state
        assert list(map(mass, out)) == self.totals
        assert 3*self.totals[0] == mass(state) and len(set(self.totals)) == 1
        return out


def trisection(pool, A, query):
    """Assign queries to all components in a working pool using Lemma 3."""
    N = sum(len(g)*n for g, n in pool.items())
    assert N % 3 == 0 and N >= 60*A*A and max(map(len, pool)) <= A
    before = query.totals.copy()
    count = 0
    def c(g):
        _, _, d, e, _, _ = mark(g)
        return len(g)-d-e+1
    for (g, h), n in groups(pool, c, 2, lambda _: 3*A-count):
        query.add(g, isolate(g, 2), n)
        query.add(h, isolate(h, 0), n)
        count += n
    assert count == 3*A
    couples = Counter()
    for pair, n in groups(pool, lambda g: mark(g)[2], 2, lambda _: N):
        couples[pair] += n
    def gap(pair):
        return mark(pair[0])[2]-mark(pair[0])[3]
    count = base = 0
    blocks = []
    for ((g, j), (h, k)), n in groups(couples, gap, 2, lambda _: 3*A-count):
        blocks.append((g, j, h, k, n))
        base += n*(mark(g)[2]+mark(h)[3]-2)
        count += n
    assert count == 3*A
    for (g, h), n in couples.items():
        pool[g] += n
        pool[h] += n
    need = N//3-(query.totals[0]-before[0])-base
    assert need >= 0
    # Try larger pairs first and stop at the first oversized pair.
    pool = Counter(dict(sorted(pool.items(), key=lambda item: -len(item[0]))))
    pairs = groups(pool, len, 2, lambda _: N)
    stopped = False
    for (g, h), n in pairs:
        used = 0 if stopped else min(n, need//len(g))
        query.add(g, whole(g, 0), used)
        query.add(h, whole(h, 2), used)
        need -= used*len(g)
        if used != n:
            stopped = True
            query.add(g, whole(g, 1), n-used)
            query.add(h, whole(h, 1), n-used)
    increases = need
    assert 0 <= need <= A
    for g, j, h, k, n in blocks:
        up = min(need, n)
        need -= up
        query.add(g, isolate(g, 1), n-up)
        query.add(j, whole(j, 1), n-up)
        _, v, d, _, side, _ = mark(g)
        u, _, degree, _, aux_side, _ = mark(j)
        assert d == degree
        query.add(g, side ^ {v}, up)
        query.add(j, aux_side ^ {u}, up)
        query.add(h, parts(h)[2]-isolate(h, 1), n)
        query.add(k, whole(k, 1), n)
    assert need == 0
    for g, n in pool.items():
        query.add(g, whole(g, 1), n)
    assert all(a-b == N//3 for a, b in zip(query.totals, before))
    return increases


def ordinary(pool):
    return Counter({(0, g): n for g, n in pool.items()})


def forget(state):
    out = Counter()
    for (_, g), n in state.items():
        out[g] += n
    return out


def invariant(state, h):
    B = size(h)
    assert mass(state) == 3**(37+h)
    assert state[0, EDGE] >= 3*B
    counts = Counter()
    for (tag, g), n in state.items():
        assert tag in (0, 1, 2) and n > 0
        counts[tag] += n
        assert (tag == 0) == (len(g) <= B)
        if tag == 1:
            assert 2*len(g) <= 3*B
        if tag == 2:
            assert 5*len(g) <= 6*B
    assert counts[1] <= 9*B and counts[2] <= 14*B


def start(pool, h):
    assert sum(len(g)*n for g, n in pool.items()) == 3**(38+h)
    query = Query()
    units = trisection(pool.copy(), size(h), query)
    children = query.replay(ordinary(pool))
    for state in children:
        invariant(state, h)
    return children, units


def reduce_size(state, h):
    invariant(state, h)
    N, B, b = mass(state), size(h), size(h-1)
    query = Query()
    pool = Counter()
    for (tag, g), n in state.items():
        if tag:
            query.add(g, half(g)[1], n, tag)
        else:
            pool[g] += n
    pool[EDGE] -= 3*B
    if not pool[EDGE]:
        del pool[EDGE]
    for i in range(3):
        for g, n in take(pool, 3*b).items():
            query.add(g, isolate(g, i), n)
    targets = [N//3-B-f for f in query.totals]
    W = sum(targets)
    assert W > N//2 and min(targets) > 0 and sum(query.totals) < 40*B*B
    pure = targets[0]+targets[2]
    assert 16*B*(3*pure-2*W)**2 < W*W
    options = []
    need = pure
    for g, n in pool.items():
        a = len(g)
        low, high, _ = bracket(g, Fraction(a*targets[1], W))
        p, q = a-degree_sum(g, high), a-degree_sum(g, low)
        assert 0 <= p*W <= pure*a <= q*W and max(q, a-p) <= b
        assert (p-q)**2 <= a
        options.append((g, n, high, low, p, q))
        need -= n*p
    room = targets[0]
    for g, n, small, big, p, q in options:
        more = min(n, need//(q-p)) if p != q else 0
        need -= more*(q-p)
        for count, chosen, value in ((n-more, small, p), (more, big, q)):
            allowed = min(count, room//value) if value else count
            room -= allowed*value
            query.add(g, chosen, allowed)
            query.add(g, parts(g)[2]-chosen, count-allowed)
    assert 0 <= room <= B and 0 <= need and need*need <= B
    deviations = [-room, need, room-need]
    assert query.totals == [N//3-B+x for x in deviations]
    for i, x in enumerate(deviations):
        query.add(EDGE, whole(EDGE, i), B-x)
    children = query.replay(state, b)
    for child in children:
        invariant(child, h-1)
    return children, deviations


def contract(state):
    """One of the twenty exact contractions, including its entire remainder."""
    N, A = mass(state), 54
    pool = forget(state)
    assert 3**18 <= N <= 3**37 and max(map(len, pool)) <= A
    query = Query()
    left = N
    def limit(key):
        return (left-180000)//(6*key[0])
    def typ(g):
        return len(g), half(g)[0]
    for batch, n in groups(pool, typ, 6, limit):
        a = len(batch[0])
        left -= n*6*a
        query.add(batch[0], whole(batch[0], 0), n)
        query.add(batch[1], whole(batch[1], 2), n)
        for i, g in enumerate(batch[2:]):
            selected = half(g)[1+(i % 2)]
            if i >= 2:
                selected = parts(g)[2]-selected
            query.add(g, selected, n)
    assert 180000 <= left < 181000 and left % 3 == 0
    assert left == sum(len(g)*n for g, n in pool.items())
    units = trisection(pool, A, query)
    children = query.replay(ordinary(forget(state)))
    for child in children:
        assert 4*potential(child) <= potential(state)+4*A*left//3
        assert child[0, EDGE] >= 3*A
    return children, units, left


def binary_words(g):
    """Build and replay the binary decision paths for a single component."""
    r = 1+(len(g)-1).bit_length()
    left, _, _, degrees = parts(g)
    offset, prefix, neighbours = 0, {}, {}
    for i in sorted(left, key=lambda i: (-degrees[i], i)):
        t = (degrees[i]-1).bit_length()
        assert offset % (1 << t) == 0
        prefix[i] = format(offset, '0%db' % r)[:r-t]
        neighbours[i] = {v: format(j, '0%db' % t) if t else ''
                         for j, v in enumerate(sorted(v for u, v in g if u == i))}
        offset += 1 << t
    assert offset <= 1 << r
    # At an actual history query the shore of the prefix, then a neighbour set.
    words = set()
    for u, v in g:
        history = ''
        for j in range(r):
            known = [i for i in left if history.startswith(prefix[i])]
            if known:
                assert known == [u]
                k = j-len(prefix[u])
                query = {x for x, s in neighbours[u].items() if s[k] == '1'}
            else:
                query = {i for i in left if prefix[i].startswith(history+'1')}
            history += str((u in query)+(v in query))
        assert history == prefix[u]+neighbours[u][v]
        words.add(history)
    assert len(words) == len(g)
    return r


def finish(state):
    """Lay out aligned ternary subtrees for all copies via runs of equal length."""
    N = 3**17
    assert mass(state) == N and 9*potential(state) <= 2*N
    demands = Counter()
    for (_, g), n in state.items():
        if len(g) >= 2:
            leaves = 3**binary_words(g)
            assert 2*leaves <= 9*len(g)*(len(g)-1)
            demands[leaves] += n
    offset = 0
    for leaves in sorted(demands, reverse=True):
        assert offset % leaves == 0
        offset += demands[leaves]*leaves
    assert offset <= N and 2*offset <= 9*potential(state)
    # Vacancies are the unreserved leaves plus unused leaves inside subtrees.
    actual = N-state[0, EDGE]
    assert actual <= offset and (N-offset)+(offset-actual) == state[0, EDGE]
    return offset

