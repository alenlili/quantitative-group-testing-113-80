"""Exact input generators for Lemmas 2 and 3 and for complete selected histories."""
from collections import Counter
from math import isqrt

from queries import Query, Rect, cap, mass
from many import allocate


BUDGETS = (40, 41, 100, 101, 256)


def put(g, x, y, c):
    assert min(x, y, c) >= 0
    if c*x*y:
        g[max(x, y), min(x, y)] += c


def stars_for(g, s, b):
    count, r = divmod(s, b)
    put(g, b, 1, count)
    put(g, r, 1, 1)


def near(t, S):
    """Exact star total. The first short-side bucket needs two different shapes."""
    N, b = 3**t, cap(t)
    g = Counter()
    stars_for(g, S, b)
    R = N-S
    put(g, 2, 2, 1)
    x = b//2
    copies = (R-4-40)//(2*x)
    put(g, x, 2, copies)
    R -= 4+2*x*copies
    put(g, 3, 3, R % 4)
    R -= 9*(R % 4)
    n6 = 2 if R % 8 else 0
    put(g, 3, 2, n6)
    put(g, 4, 2, (R-6*n6)//8)
    assert mass(g) == N and sum(x*c for (x, y), c in g.items() if y == 1) == S
    return g


def inputs(t):
    N, n, b = 3**t, 2**t, cap(t)
    for S in (0, 1, b, 100*b*b-1, 100*b*b, 100*b*b+1):
        yield near(t, S)
    for extra in (((2, 2, 1),), ((4, 2, 1), (6, 3, 1)), ((3, 3, 1),)):
        g = Counter()
        for x, y, c in extra:
            put(g, x, y, c)
        stars_for(g, N-mass(g), N//n)
        yield g
    # Empty nonstar batch, then exactly one deferred nonstar. The latter
    # disappears in one pure first reply and survives in the other.
    yield Counter({(1, 1): N})
    yield Counter({(3, 3): 5, (1, 1): N-45})
    for h in (n//2, n//2+1, n//2-1):
        g = Counter()
        put(g, b//2, 2, n-h)
        a, r = divmod(N-mass(g), h)
        put(g, a, 1, h-r)
        put(g, a+1, 1, r)
        assert g.total() == n
        yield g
    for x, y in ((3, 3), (isqrt(N//n), isqrt(N//n)), (N//(3*n), 3)):
        g = Counter()
        put(g, x, y, N//(x*y))
        stars_for(g, N-mass(g), b)
        yield g


def root(k, initial):
    """All components satisfy the exact root threshold, including any padding."""
    N, n = 3**k, 2**k
    D = (N-1)//(n-1)
    side = isqrt(D)
    g = Counter()
    S = {"few": 0, "many": 100*cap(k)**2, "padded": N//3}[initial]
    put(g, side, side, (N-S)//(side*side))
    if initial == "padded":
        put(g, 1, 1, N-mass(g))
    else:
        stars_for(g, N-mass(g), D)
    assert max(x*y for x, y in g) <= D and mass(g) == N and g.total() >= n
    return g


def fill_checks():
    stats = Counter()
    for t in (39, 40, 100, 101, 256):
        b, n = cap(t), 2**t
        long = Rect(b, 1, 1, "star")
        unit = Rect(1, 1, 1, "star")
        for stars in (Counter({long: 25*b}), Counter({unit: 25*b*b}),
                      Counter({long: 25*b-1, unit: b})):
            S = mass(stars)
            assert S == 25*b*b
            a, z = (S+2)//3-3*b, S//3+3*b
            for goals in ((a, z), (z, a)):
                q = Query()
                m = min(n, stars.total())
                marks = allocate(q, stars, t, m, [0, 1], goals, stats)
                assert tuple(map(mass, q.out)) == (goals[0], S-sum(goals), goals[1])
                assert all(q.out[i*2].total() >= marks[i] for i in (0, 1))
                assert all(p.x <= cap(t-1) for i in (0, 2) for p in q.out[i])
    return stats["fill_calls"]
