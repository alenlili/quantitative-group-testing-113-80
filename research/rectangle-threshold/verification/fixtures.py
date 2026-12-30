"""Run with Python 3.10+ and assertions enabled. No dependencies or file writes."""
from collections import Counter
from math import isqrt
from random import Random

from rectangles import Piece, Split, half, pure, weight


def fixtures(rules):
    N = rules.N
    amax = int(rules.q)
    root = isqrt(amax)
    odd = root - (root % 2 == 0)

    def repeated(a,b):
        count, rem = divmod(N, a*b)
        graph = Counter({(a,b):count})
        if rem:
            graph[1,rem] += 1
        return graph

    # The most common extremal aspect ratios, both even and odd products.
    for a,b in [(1,1),(1,amax),(2,amax//2),(3,3),(3,amax//3),
                (4,amax//4),(odd,odd),(root,amax//root)]:
        yield repeated(a,b)

    # The first R groups need more than one shape. The unpaired shapes
    # include large stars and nonstars even when the bulk is tiny.
    graph = Counter({(1,amax):5*rules.R//2+1,(2,amax//2):4*rules.R+3,
                     (odd,odd):1,(3,3):3,(root-1,root+1):1})
    graph[1,1] += N-sum(x*y*c for (x,y),c in graph.items())
    yield graph

    # The only ordinary nonstar pair must be early: rounding up is infeasible.
    graph = Counter({(1,amax):5*rules.R,(2,amax//2):2})
    graph[1,1] = N-sum(x*y*c for (x,y),c in graph.items())
    yield graph

    rng = Random(rules.t)
    for _ in range(8):
        shapes = [(1,amax),(2,amax//2),(3,3),(odd,odd)]
        for _ in range(12):
            a = rng.randint(1,root)
            shapes.append((a,rng.randint(a,amax//a)))
        rng.shuffle(shapes)
        graph, rem = Counter(), N
        for k,(a,b) in enumerate(shapes):
            cap = rem//(a*b*(len(shapes)-k))
            count = rng.randint(1,cap)
            graph[a,b] += count
            rem -= a*b*count
        n, rem = divmod(rem,amax)
        graph[1,amax] += n
        if rem:
            graph[1,rem] += 1
        yield graph


def test_local():
    checks = 0
    for a in range(1,65):
        for b in range(a,129):
            p = Piece(a,b,a,b,"X")
            assert pure(p,half(p)) == (p.area+1)//2
            if a >= 2:
                assert 9*pure(p,half(p)) <= 5*p.area
                assert 3*((a+1)//2)*((b+1)//2) <= p.area+a
            for high in (0,1):
                split = Split()
                split.five(p,high,1)
                assert split.totals == [p.area+high,3*p.area-2*high,p.area+high]
                for i in range(3):
                    assert split.bins[i][p.smaller(1,1)._replace(kind="R")] == 1
                    assert weight(split.bins[i]) == split.totals[i]
                checks += 1
    return checks
