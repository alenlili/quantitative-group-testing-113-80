"""Finite star forests. Sparse certificates and two ranked convolutions.

Pass lengths as a list or tuple of nonnegative Python integers. Zero rows
keep their index. Input labels are 0,1,... in the supplied order. A certificate is a
dict prefix -> list of (label, 1-based canonical slot), including empty
frontier tables. All routines use exact Python integers.
"""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from math import comb


def _sequence(x):
    if type(x) not in (list, tuple):
        raise TypeError("expected list or tuple; materialize iterators before use")


def check(k, a):
    _sequence(a)
    if type(k) is not int or k < 0 or any(type(x) is not int or x < 0 for x in a):
        raise ValueError("nonnegative integers required")


def part(xs):
    return tuple(sorted((x for x in xs if x), reverse=True))


@lru_cache(None)
def V(k, j):
    if j > k:
        return 0
    return (1 << k) - sum(comb(k, i) for i in range(j))


def g(k, i):
    if i < 1:
        raise ValueError("1-based slot required")
    return V(k, (i - 1).bit_length())


def H(k, n):
    return sum(comb(k, j) * min(n, 1 << j) for j in range(k + 1))


def violation(k, a):
    check(k, a)
    total = limit = 0
    for i, value in enumerate(part(a), 1):
        total += value
        limit += g(k, i)
        if total > limit:
            return i, total, limit
    return None


def canonical(k, p):
    return all(x <= g(k, i) for i, x in enumerate(p, 1))


def labels(a):
    _sequence(a)
    return sorted((i for i, x in enumerate(a) if x), key=lambda i: (-a[i], i))


def canonical_table(a):
    return {"": [(label, i) for i, label in enumerate(labels(a), 1)]}


def verify_table(k, a, table, enforce_bound=True):
    """Check by prefix, incidence and addition only, without expanding words."""
    check(k, a)
    if not isinstance(table, dict) or not table:
        raise ValueError("empty table")
    inside = set()
    sides = set()
    load = [0] * len(a)
    for v, rows in table.items():
        _sequence(rows)
        if type(v) is not str or len(v) > k or set(v) - set("012"):
            raise ValueError("invalid prefix")
        for j in range(len(v)):
            inside.add(v[:j])
        seen, slots = set(), set()
        for pair in rows:
            _sequence(pair)
            i, b = pair
            if (type(i) is not int or type(b) is not int or
                    not 0 <= i < len(a) or not 1 <= b <= 1 << (k-len(v)) or
                    i in seen or b in slots):
                raise ValueError("label or slot conflict")
            seen.add(i)
            slots.add(b)
            load[i] += g(k-len(v), b)
            for j, c in enumerate(v):
                if c == "1":
                    continue
                if (v[:j], i, "2" if c == "0" else "0") in sides:
                    raise ValueError("opposite pure answers")
                sides.add((v[:j], i, c))
    if inside.intersection(table) or len(table) != 2*len(inside)+1:
        raise ValueError("not a complete frontier")
    marks = sorted(v for v in inside if all(v+c in table for c in "012"))
    if enforce_bound and len(marks) > max(0, len(part(a))-1):
        raise ValueError("too many marks")
    if any(y < x for x, y in zip(a, load)):
        raise ValueError("insufficient supply")
    return marks, load


def slot_words(k, slot):
    """Generate the g_k(slot) words, in bands. Can stop early."""
    bits = slot-1
    for j in range(bits.bit_length(), k+1):
        for J in combinations(range(k), j):
            w = ["1"] * k
            for t, pos in enumerate(J):
                w[pos] = "2" if (bits >> t) & 1 else "0"
            yield "".join(w)


def expand(k, a, table):
    verify_table(k, a, table)
    out = [[] for _ in a]
    for v, rows in sorted(table.items()):
        for i, b in rows:
            if len(out[i]) == a[i]:
                continue
            for w in slot_words(k-len(v), b):
                out[i].append(v+w)
                if len(out[i]) == a[i]:
                    break
    return out


def check_words(k, a, rows):
    check(k, a)
    _sequence(rows)
    if len(rows) != len(a):
        raise ValueError("number of labels")
    used = set()
    for x, ws in zip(a, rows):
        _sequence(ws)
        if len(ws) != x:
            raise ValueError("incorrect row length")
        pure = {}
        for w in ws:
            if type(w) is not str or len(w) != k or set(w)-set("012") or w in used:
                raise ValueError("invalid word or collision")
            used.add(w)
            for j, c in enumerate(w):
                if c != "1" and pure.setdefault(w[:j], c) != c:
                    raise ValueError("opposite pure answers")
    return len(used)


def query(rows, v):
    """Return centers and (label, leaf number) in the next test."""
    _sequence(rows)
    centers, leaves = [], []
    for i, ws in enumerate(rows):
        _sequence(ws)
        active = [(j, w[len(v)]) for j, w in enumerate(ws)
                  if len(w) > len(v) and w.startswith(v)]
        center = any(c == "2" for _, c in active)
        if center:
            centers.append(i)
        leaves.extend((i, j) for j, c in active if int(c)-center == 1)
    return centers, leaves


def shape_bounds(a):
    """Rectangle bounds on the full shape count without building the domain.

    Each j by a[j-1] rectangle fits. The n by max(a) rectangle contains all.
    """
    check(0, a)
    p = part(a)
    if not p:
        return 1, 1
    return (max(comb(x+j, j) for j, x in enumerate(p, 1)),
            comb(p[0]+len(p), len(p)))


class Domain:
    """Represent the deletion-closed family by sorted shapes."""
    def __init__(self, p):
        check(0, p)
        self.top = part(p)
        self.states = []
        work = [()]
        while work:
            b = work.pop()
            self.states.append(b)
            j = len(b)
            if j < len(self.top):
                high = min(b[-1], self.top[j]) if b else self.top[j]
                work.extend(b+(x,) for x in range(1, high+1))
        self.states.sort(key=lambda x: (sum(x), x))
        self.children = {}
        for private in (False, True):
            down = {}
            for b in self.states:
                d = []
                for x, m in Counter(b).items():
                    t = list(b)
                    t.remove(x)
                    if not private and x > 1:
                        t.append(x-1)
                    d.append((part(t), m if private else m*x))
                down[b] = d
            self.children[private] = down

    def convolution(self, f, h, private, cap):
        """f,h map shapes to minimum nonnegative costs. Missing means +inf.

        private=True splits whole rows. False splits individual edges.
        Return the minimum possible sum of costs, discarding sums > cap.
        """
        rank = len if private else sum
        down = self.children[private]

        def zeta(cost):
            z = {}
            for b in self.states:
                r = rank(b)
                w = defaultdict(int)
                for c, mult in down[b]:
                    for (j, t), val in z[c].items():
                        w[j, t] += mult * val
                for key, val in w.items():
                    q, rem = divmod(val, r-key[0])
                    assert not rem
                    w[key] = q
                if b in cost and cost[b] <= cap:
                    w[r, cost[b]] = 1
                z[b] = w
            return z

        zz, hh = zeta(f), None
        hh = zz if f is h else zeta(h)
        layer = {}
        for b in self.states:
            r = rank(b)
            v = defaultdict(int)
            for (j, s), x in zz[b].items():
                for (l, t), y in hh[b].items():
                    if j+l >= r and s+t <= cap:
                        v[j+l, s+t] += x*y
            if v:
                layer[b] = v

        # Inverse by sum of (-D)^j/j!, D deletes one atom.
        sums = defaultdict(Counter)
        j = 0
        while layer:
            for b, v in layer.items():
                for (i, t), coef in v.items():
                    if i == rank(b):
                        sums[b][t] += coef*(-1 if j % 2 else 1)
            j += 1
            nxt = {}
            for b in self.states:
                r = rank(b)
                v = defaultdict(int)
                for c, mult in down[b]:
                    if c not in layer:
                        continue
                    for (i, t), coef in layer[c].items():
                        if i >= r:
                            v[i, t] += mult*coef
                if v:
                    for key, coef in v.items():
                        q, rem = divmod(coef, j)
                        assert not rem
                        v[key] = q
                    nxt[b] = v
            layer = nxt
        ans = {}
        for b, counts in sums.items():
            assert all(x >= 0 for x in counts.values())
            if any(counts.values()):
                ans[b] = min(t for t, x in counts.items() if x)
        return ans


def split(x, f, h, private, budget):
    """Self-reduction with a fixed, labeled prefix and symmetric suffix."""
    left, right = [], []
    for i, a in enumerate(x):
        domain = Domain(x[i+1:])
        for z in ((0, a) if private else range(a+1)):
            l, r = left+[z], right+[a-z]
            u, v = {}, {}
            for s in domain.states:
                for fixed, costs, d in ((l, f, u), (r, h, v)):
                    key = part((*fixed, *s))
                    if key in costs:
                        d[s] = costs[key]
            cost = domain.convolution(u, v, private, budget)
            if domain.top in cost:
                left, right = l, r
                break
        else:
            raise AssertionError("lost a feasible residual split")
    assert f[part(left)]+h[part(right)] <= budget
    return left, right


class Solver:
    def __init__(self, k, a):
        check(k, a)
        self.k = k
        self.a = tuple(a)
        self.limit = max(0, len(part(a))-1)
        self.domain = Domain(a)
        self.tables = [{p: 0 for p in self.domain.states if sum(p) <= 1}]
        self.pure = [{}]
        for r in range(1, k+1):
            last = self.tables[-1]
            u = self.domain.convolution(last, last, True, self.limit)
            self.pure.append(u)
            t = self.domain.convolution(last, u, False, self.limit)
            row = {}
            for p in self.domain.states:
                if canonical(r, p):
                    row[p] = 0
                elif p in t and self.limit:
                    row[p] = max(1, t[p])
            self.tables.append(row)

    def certificate(self, k=None, a=None):
        if k is None:
            k = self.k
        if a is None:
            a = self.a
        check(k, a)
        if k > self.k or any(x > y for x, y in
                            zip(part(a), self.domain.top+(0,)*len(a))):
            raise ValueError("outside precomputed domain")
        if part(a) not in self.tables[k]:
            return None
        result = {}

        def recover(r, x, v):
            cost = self.tables[r][part(x)]
            if cost == 0:
                result[v] = canonical_table(x)[""]
                return
            old = self.tables[r-1]
            mixed, pure = split(x, old, self.pure[r], False, cost)
            left, right = split(pure, old, old, True, self.pure[r][part(pure)])
            for c, y in zip("012", (left, mixed, right)):
                recover(r-1, y, v+c)

        recover(k, a, "")
        verify_table(k, a, result)
        return result

    def trace(self):
        """All finite cost entries. Omitted entries mean infeasible up to the cap."""
        def entries(table):
            return [[list(p), table[p]] for p in sorted(table)]
        return {"k": self.k, "a": list(self.a), "bound": self.limit,
                "states": len(self.domain.states),
                "pure": list(map(entries, self.pure)),
                "costs": list(map(entries, self.tables)),
                "accepted": self.domain.top in self.tables[-1]}


def solve(k, a):
    """Exact, no B1 dependency. For large inputs use the paper's filters first."""
    check(k, a)
    p = part(a)
    if not p or k >= (len(p)-1).bit_length()+(p[0]-1).bit_length():
        # Slot n already has at least 2^(k-ceil(log2 n)) words.
        return canonical_table(a)
    if violation(k, a):
        return None
    if canonical(k, p):
        return canonical_table(a)
    return Solver(k, a).certificate()


if __name__ == "__main__":
    import sys, json
    if sys.argv[1:2] == ["--bounds"]:
        a = list(map(int, sys.argv[2:]))
        lo, hi = shape_bounds(a)
        try:
            output = json.dumps({"lower": lo, "upper": hi})
        except ValueError:
            # A decimal conversion exceeded the interpreter's digit limit.
            output = json.dumps({"format": "hex", "lower": hex(lo), "upper": hex(hi),
                                 "lower_bits": lo.bit_length(), "upper_bits": hi.bit_length()})
        print(output)
        sys.exit()
    trace = sys.argv[1:2] == ["--trace"]
    k, *a = map(int, sys.argv[2:] if trace else sys.argv[1:])
    if trace:
        print(json.dumps(Solver(k, a).trace()))
    else:
        table = solve(k, a)
        print(json.dumps({"solvable": table is not None, "frontier": table,
                          "prefix_violation": violation(k, a) if table is None else None}))
