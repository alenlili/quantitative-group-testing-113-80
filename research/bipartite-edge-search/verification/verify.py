"""Finite cross-checks for both editions of the paper. Python 3.10+, stdlib."""
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import isqrt
import json
from pathlib import Path

from construction import (
    EDGE, Query, binary_words, bracket, components, contract,
    degree_sum, finish, half, invariant, ordinary,
    parts, potential, reduce_size, size, start, trisection
)


def finite_graphs():
    """A separate 16-bit model for all labelled subgraphs of K_{4,4}."""
    endpoints = [(1 << u, 1 << v) for u, v in product(range(4), range(4, 8))]
    incident = {1 << v: sum(1 << i for i, uv in enumerate(endpoints)
                            if 1 << v in uv) for v in range(8)}
    masks = []
    for query in range(256):
        counts = [0, 0, 0]
        for i, (u, v) in enumerate(endpoints):
            counts[bool(u & query)+bool(v & query)] |= 1 << i
        masks.append(counts)
    marks = targets = 0
    lists, seen_pairs = set(), set()
    for bits in range(1, 1 << 16):
        a = bits.bit_count()
        degree = {v: (row & bits).bit_count() for v, row in incident.items()}
        for i, (u, v) in enumerate(endpoints):
            if not bits & (1 << i):
                continue
            marks += 1
            side = 15
            if degree[u] < degree[v]:
                u, v, side = v, u, 240
            d, e = degree[u], degree[v]
            for chosen, x, y in ((u | v, a-d-e+1, 1), (side ^ u ^ v, d-1, e-1),
                                 (side ^ u, d, 0), (side ^ v, 0, e)):
                p0, mixed, p2 = masks[chosen]
                assert (bits & p0).bit_count() == x and (bits & p2).bit_count() == y
                if chosen == side ^ u ^ v:
                    assert bits & mixed & (incident[u] | incident[v]) == 1 << i
        # Test both possible tie choices of the low-degree side by enumeration.
        T = isqrt(a)
        shores = [tuple(degree[1 << j] for j in range(k, k+4)) for k in (0, 4)]
        scores = [sum(d for d in shore if d <= T) for shore in shores]
        for score, shore in zip(scores, shores):
            if score < max(scores) or shore in lists:
                continue
            lists.add(shore)
            sums = {0}
            for d in shore:
                sums |= {x+d for x in sums}
            ordered = sorted(sums)
            assert ordered[0] == 0 and ordered[-1] == a
            assert max(y-x for x, y in zip(ordered, ordered[1:])) <= T
        # Keep one labelled representative of each ordered pair of shore lists.
        if tuple(shores) in seen_pairs:
            continue
        seen_pairs.add(tuple(shores))
        g = tuple((i//4, -(i % 4)-1) for i in range(16) if bits & (1 << i))
        for k in range(2*a+1):
            x = Q(k, 2)
            l, r, side = bracket(g, x)
            assert l <= side and r <= side
            m, n = degree_sum(g, l), degree_sum(g, r)
            assert m <= x <= n and n-m <= T
            targets += 1
    return dict(edge_sets=65535, marked_edges=marks, side_lists=len(lists),
                degree_pairs=len(seen_pairs), bracket_calls=targets)


def arithmetic():
    for h in range(513):
        B, N = size(h), 3**(37+h)
        x, y = 3**h, 2**h
        # Check the exact floor independently, including equality at squares.
        z = (B-16)*y-4*x
        assert 0 <= z and z*z <= 256*x*y < (z+y)**2
        assert N*N >= 10**6*B**5 and 3*N >= 60*B*B
        assert 2*(3*B+40*B*B) < N
        old = (64*(x+y)+isqrt(128**2*x*y))//y
        assert size(h+12) > old
        if not h:
            assert B == 36
            continue
        b = size(h-1)
        assert B > b and 12*b-8*B > 0 and (12*b-8*B)**2 >= 169*B
        assert 9*B <= 14*b
        for cap, new in [(Q(3*B, 2), Q(6*b, 5)), (Q(6*B, 5), b)]:
            assert 2*new >= cap and (2*new-cap)**2 >= cap
        assert (12*40*B*B)**2*B < (N-3*B-40*B*B)**2
    A = 54
    matches = types = residue = 0
    for diff in range(A):
        pairs = [(d, d-diff) for d in range(diff+1, A+1) if 2*d-diff <= A+1]
        for (d, e), (f, g) in product(pairs, repeat=2):
            assert d-1+g-1 == e-1+f-1 and d+g-1 == e+f-1
            assert d+g-1 == d-1+g-1+1
            matches += 1
    for a in range(1, A+1):
        choices = 0
        for p in range(a//2+1):
            q = a-p
            if (q-p)**2 > a:
                continue
            types += 1
            choices += 1
            residue += 5*a
            rows = [(a, 0, 0), (0, 0, a), (p, q, 0),
                    (q, p, 0), (0, p, q), (0, q, p)]
            for row in zip(*rows):
                assert sum(row) == 2*a
                assert 4*sum(x*(x-1) for x in row) <= 6*a*(a-1)
        assert choices <= 5
        if a > 1:
            assert 2*3**(1+(a-1).bit_length()) <= 9*a*(a-1)
    assert residue <= 25*A*A < 60*A*A <= 180000 < 180000+6*A < 181000 < 3**18
    bound = A*Q(3, 4)**20 + Q(4*A*181000, 3**19)
    assert bound < Q(41, 200) < Q(2, 9)
    populations = 0
    for k in range(1, 10):
        M = 3**(k-1)
        assert M % 2 and all(j*(3-j) % 2 == 0 for j in range(4))
        for s in range(3*M//2+1):
            populations += 1
            left, totals = s, []
            for i in range(3):
                n = min(left, M//2)
                left -= n
                totals.append(2*n)
            assert left in (0, 1)
            totals[0] += left
            totals[1] += left
            assert min(M-a for a in totals) >= 0 and sum(totals) == 2*s
    return dict(h_checked=[0, 512], compatible_degree_pairs=matches,
                half_types=types, max_no_six=residue, z_upper=str(bound),
                star_populations=populations)


def star(a):
    return tuple((i, -1) for i in range(a))


def path(a):
    return tuple(sorted(((i+1)//2, -1-i//2) for i in range(a)))


def grid(r, c, holes=0):
    return tuple(sorted((i, -1-j) for i in range(r) for j in range(c)
                        if i != j or i >= holes))


def families(kind, h):
    A = size(h)
    t = isqrt(A)
    if kind == "path":
        shapes = [path(A)]
    elif kind == "stars":
        shapes = [star(A)]
    elif kind == "sparse":
        shapes = [path(A), grid(t, t, t), grid(2, A//2, 1), star(A-1), grid(t, t)]
    elif kind == "matching":
        shapes = [EDGE]
    elif kind == "cycles":
        shapes = [grid(2, 2), star(4), path(4),
                  ((0, -3), (0, -2), (0, -1), (1, -1))]
    elif kind == "no-blank":
        # K_{5,6} with three disjoint edges deleted has exactly 27 edges.
        shapes = [grid(5, 6, 3)]
    else:
        raise ValueError(kind)
    copies, spare = divmod(3**(38+h), sum(map(len, shapes)))
    if kind == "no-blank":
        assert not spare
    out = Counter({g: copies for g in shapes})
    if spare:
        out[EDGE] += spare
    for g in out:
        assert len(g) == len(set(g)) <= A and list(components(g)) == [g]
    return out


def local_checks():
    """Hit both marks at their numerical limits and both reply directions."""
    h = 9
    B, N = size(h), 3**(37+h)
    g1, g2 = star(3*B//2), path(6*B//5)
    rem = N-9*B*len(g1)-14*B*len(g2)-3*B
    n, r = divmod(rem, B)
    state = Counter({(1, g1): 9*B, (2, g2): 14*B, (0, star(B)): n, (0, EDGE): 3*B+r})
    children, errors = reduce_size(state, h)
    second = [sum(n for (tag, _), n in child.items() if tag == 2) for child in children]
    assert max(second) == 9*B
    # Deliberately use six non-identical components with the same half type.
    shapes = [star(4), grid(2, 2), path(4)]*2
    assert all(half(g)[0] == 2 for g in shapes)
    state = ordinary(Counter(shapes))
    batch = Query()
    for i, g in enumerate(shapes):
        chosen = (frozenset() if i == 0 else parts(g)[2] if i == 1
                  else half(g)[1+i % 2])
        if i >= 4:
            chosen = parts(g)[2]-chosen
        batch.add(g, chosen, 1)
    assert all(4*potential(child) <= potential(state) for child in batch.replay(state))
    # Include the exact minimum N allowed by the trisection lemma.
    adjusts = []
    for A in range(1, 55):
        for extra in sorted({0, 3*(A-1)}):
            pool = Counter({star(A): 60*A})
            if extra:
                pool[EDGE] += extra
            query = Query()
            units = trisection(pool.copy(), A, query)
            adjusts.append(units)
            assert units == extra//3
            for child in query.replay(ordinary(pool)):
                assert child[0, EDGE] >= 3*A
    assert max(adjusts) > 0
    # Force every pairing to use different labelled components. Place no
    # restrictions on the three signatures beyond those in the proof.
    pool = Counter()
    total = 0
    for bits in range(1, 1 << 16):
        g = tuple(sorted((i//4, -1-i%4) for i in range(16) if bits & (1 << i)))
        if len(g) < 7 or list(components(g)) != [g]:
            continue
        pool[g] += 1
        total += len(g)
        if total >= 60*16**2 and total % 3 == 0:
            break
    query = Query()
    changes = trisection(pool.copy(), 16, query)
    assert max(pool.values()) == 1
    for child in query.replay(ordinary(pool)):
        assert child[0, EDGE] >= 48
    words = 0
    for a in range(2, 55):
        for g in (star(a), path(a)):
            binary_words(g)
            words += len(g)
    for t in range(3, 8):
        for holes in range(t+1):
            g = grid(t, t, holes)
            binary_words(g)
            words += len(g)
    return dict(saturated_mark_step_errors=errors, type_II_by_reply=second,
                trisections=len(adjusts), max_units=max(adjusts),
                distinct_labelled_components=len(pool), distinct_total=total,
                distinct_adjustments=changes,
                nonisomorphic_six=True, individual_binary_words=words)


def sample(kind, h, direction):
    """Replay every child of each sampled node. Stop at the prefix allocation."""
    pool = families(kind, h)
    children, first_units = start(pool, h)
    route = []
    def select(children):
        i = ((len(route)*7+len(route)//3+1) % 3
             if direction == "vary" else int(direction))
        route.append(str(i))
        return children[i]
    state = select(children)
    errors = []
    for j in range(h, 0, -1):
        children, delta = reduce_size(state, j)
        errors.append(delta)
        state = select(children)
    invariant(state, 0)
    root_P = potential(state)
    units, residues = [], []
    for _ in range(20):
        children, used, R = contract(state)
        units.append(used)
        residues.append(R)
        state = select(children)
    # Check the final prefix allocation on all three children of the last node.
    costs = [finish(child) for child in children]
    return dict(family=kind, h=h, route=''.join(route), root_units=first_units,
                root_total=3**(38+h), deviations=errors, pre_contraction_P=root_P,
                residual_range=[min(residues), max(residues)], contraction_units=sum(units),
                final_P=potential(state), reservation_by_last_reply=costs)


def main():
    if not __debug__:
        raise RuntimeError("Run without -O so that checks are active.")
    report = dict(arithmetic=arithmetic(), local=local_checks(), finite=finite_graphs())
    report["paths"] = [
        sample(kind, h, direction)
        for kind, h in [("matching", 1), ("cycles", 0), ("no-blank", 2), ("path", 5),
                        ("stars", 7), ("sparse", 6)]
        for direction in ("0", "1", "2", "vary")
    ]
    path = Path(__file__).with_name("results.json")
    if json.loads(path.read_text(encoding="utf-8")) != report:
        raise AssertionError("recomputed report differs from results.json")
    print("Recomputed report matches results.json")
    print(json.dumps({k: v for k, v in report.items() if k != "paths"}, indent=2))
    print("Paths:", len(report["paths"]),
          "query nodes (with repeats):", sum(len(p["route"]) for p in report["paths"]))
    print("OK")
    return report


if __name__ == "__main__":
    main()
