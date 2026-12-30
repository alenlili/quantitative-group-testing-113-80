"""Local checks independent of the multiplicity formulas for complete blocks."""
from collections import Counter, defaultdict

from few import quintets
from queries import Query, Rect, cap, mass, subset, untag


def by_incidence(x, y, i, j, reply):
    """Build a labeled bipartite graph and recover components by connectivity."""
    adjacency = defaultdict(set)
    chosen = set(range(i)) | set(range(x, x+j))
    for left in range(x):
        for right in range(x, x+y):
            if (left in chosen) + (right in chosen) == reply:
                adjacency[left].add(right)
                adjacency[right].add(left)
    remaining = set(adjacency)
    sizes = Counter()
    while remaining:
        pending = [remaining.pop()]
        vertices = set()
        while pending:
            v = pending.pop()
            vertices.add(v)
            new = adjacency[v] & remaining
            pending.extend(new)
            remaining.difference_update(new)
        a = sum(v < x for v in vertices)
        b = len(vertices)-a
        assert sum(len(adjacency[v]) for v in vertices) == 2*a*b
        sizes[max(a, b), min(a, b)] += 1
    return sizes


def local_checks():
    tests = Counter()
    for y in range(1, 9):
        for x in range(y, 11):
            p = Rect(x, y, y, "special")
            for i in range(x+1):
                for j in range(y+1):
                    q = Query()
                    q.apply(p, i, j, 1)
                    for r, g in enumerate(q.out):
                        assert untag(g) == by_incidence(x, y, i, j, r)
                    tests["vertex_queries"] += 1
    for y in range(2, 65):
        for x in range(y, 129):
            p = Rect(x, y, y, "special")
            for high in (0, 1):
                q = Query()
                quintets(q, p, 1, high)
                got = tuple(map(mass, q.out))
                assert got == (p.area+high, 3*p.area-2*high, p.area+high)
                for g in q.out:
                    assert subset(g, "unit") == {Rect(1, 1, y, "unit"): 1}
                tests["quintets"] += 1
    for before in range(-15, 16):
        for delta in range(1, 16):
            for copies in range(1, 20):
                p = Rect(delta, 1, 1, "star")
                q = Query()
                skew = q.balance(p, 0, 0, copies, before)
                gap = abs(before)
                for _ in range(copies):
                    gap = abs(gap-delta)
                assert abs(skew) == gap
                assert skew == before+mass(q.out[0])-mass(q.out[2])
                tests["orientation"] += 1
    return tests


def constants():
    assert 4**40 > 90000*3**40 and 90000*1000**2 > 500*171*1001**2
    N = n = 1
    for t in range(1, 4097):
        N *= 3
        n *= 2
        D = (N-1)//(n-1)
        assert D+1 == (N+n-2)//(n-1)
        assert (n-1)*D < N and n*D < N+n
        if t < 39:
            continue
        b = cap(t)
        assert N >= 10**6*n and n**3 <= N*N and 1000*b*n <= 1001*N
        assert 3*cap(t-1) >= 2*b+1
        assert (b+1)//2 * (n//2) < N//3
        assert 12*n+39*b <= 25*b*b and 25*b*b-b >= 20*b*b
        if t >= 40:
            assert N >= 500*(t+131)*b*b
            # Isolate the radical, check the sign, then square.
            assert 4*N-3*n*b > 0 and (4*N-3*n*b)**2 > 9*b*n*n
            assert 16*N-9*n*b-36*n > 0
            assert (16*N-9*n*b-36*n)**2 > 324*n*n*b
            assert 200*b*b-9*b >= 150*cap(t-1)**2
        if t >= 100:
            d = ((b-1).bit_length()+1)//2
            assert 2**(2*d-2) < b <= 2**(2*d) and t-2*d >= 39
    cases = 0
    # Minimal prefix length and the two choices of which column is longer.
    for n in (4, 8, 16, 32, 64):
        for m in range(n+1):
            for late in range(n+3):
                for early in range(max(0, n-m-late), n+3):
                    h = (early+1)//2
                    for i in (0, 1):
                        li = (late+i)//2
                        mi = (m+1-i)//2
                        assert li+(mi+h)//2 >= n//4
                        cases += 1
    return {"rounding": [1, 4096], "parameters": [39, 4096],
            "budget": [100, 4096], "parity_cases": cases}
