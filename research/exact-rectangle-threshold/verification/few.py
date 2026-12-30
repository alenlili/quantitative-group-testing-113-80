"""Section 4. Reserve equal shorter sides, quintets and designated unit edges."""
from collections import Counter
from fractions import Fraction as F

from queries import Query, cap, endpoint, mass, subset


def reserves(nonstars, b):
    """Take disjoint reserves before pairing by shape."""
    stock = nonstars.copy()
    by_side = Counter()
    for p, c in stock.items():
        by_side[p.y] += c
    y0 = next(y for y, c in by_side.items() if y*c >= b)
    remaining = (b + y0 - 1) // y0
    strip = Counter()
    for p, c in stock.items():
        if p.y == y0 and remaining:
            take = min(c, remaining)
            strip[p] = take
            stock[p] -= take
            remaining -= take
    assert not remaining and mass(strip) <= b*b
    remaining = 6*b
    five, odd, pairs = Counter(), Counter(), Counter()
    for p, c in stock.items():
        sets = min(c//5, remaining)
        if sets:
            five[p] = sets
            remaining -= sets
            c -= 5*sets
        if c % 2:
            odd[p] = 1
        if c//2:
            pairs[p] = c//2
    assert remaining == 0
    return y0, strip, five, odd, pairs


def quintets(q, p, copies, high):
    """Product indices 1, 0 and 3 designate units in replies 2, 0 and 1."""
    x, y = p.x, p.y
    assert 0 <= high <= copies
    q.apply(p, 1, 1, copies, unit=1)
    q.apply(p, x-1, y-1, copies, unit=0)
    q.apply(p, x-1, 1, copies, unit=3)
    q.apply(p, 1, y-1, copies-high)
    q.apply(p, 0, y, copies-high)
    q.apply(p, 0, y-1, high)
    q.apply(p, 1, y, high)


def few(t, stars, nonstars, stats):
    N, b = 3**t, cap(t)
    assert mass(stars) < 100*b*b
    y0, strip, five, odd, pairs = reserves(nonstars, b)
    stats["several_long_sides"] += int(len(strip) > 1)
    K = 6*b
    E = mass(stars) + mass(strip) + mass(odd) + 5*mass(five)
    assert 500*E <= N and E <= (t+131)*b*b
    q = Query()
    skew = 0
    for p, c in stars.items():
        unit = y0 * (p.x // (2*y0))
        skew = q.balance(p, unit, 1, c, skew)
    assert skew == mass(q.out[0])-mass(q.out[2])
    assert skew % y0 == 0 and abs(skew)*2 <= b
    need = abs(skew) // y0
    stats["strip_used" if need else "strip_unused"] += 1
    for p, c in strip.items():
        take = min(need, c)
        if skew > 0:
            q.apply(p, 1, y0, take)
        else:
            q.apply(p, p.x-1, 0, take)
        need -= take
        q.apply(p, 0, y0, c-take)
    assert need == 0 and mass(q.out[0]) == mass(q.out[2])
    q.whole(odd, 1)
    c0 = mass(q.out[0]) + mass(five)
    V = mass(pairs)
    assert 2*V == N-E and 2*c0 <= E
    tau = F(N//3-c0, V)
    assert abs(tau-F(2, 3)) <= F(2, 499)
    short = N//3-c0-sum(c*((p.area+1)//2) for p, c in pairs.items())
    for p, c in pairs.items():
        step = p.area//2
        a = min(c, short//step)
        short -= a*step
        for i, j, copies, label in ((p.x, p.y, a, "late"),
                                    (p.x//2, p.y//2, c-a, "early")):
            piece = p._replace(batch=label)
            q.apply(piece, i, j, copies)
            q.apply(piece, p.x-i, p.y-j, copies)
    assert 0 <= short <= b
    stats["row_1_used" if short else "only_row_0"] += 1
    for p, c in five.items():
        high = min(c, short)
        short -= high
        quintets(q, p, c, high)
    assert not short
    result = {}
    for i, g in enumerate(q.finish(t, stars + nonstars, stats)):
        token = subset(g, "unit")
        assert mass(token) == token.total() == K
        special = subset(g, "star", "special")
        C = mass(special)
        assert C+K <= E
        for p in subset(g, "star"):
            assert max(0, 2*p.x-b)**2 <= 4*b
        a, d = subset(g, "early"), subset(g, "late")
        H, L = mass(a), mass(d)
        assert 2*L <= 3*H and (i != 1 or L == 0)
        W = L+H
        assert W == N//3-K-C and W > 0
        q2 = Query()
        v = q2.halve(special)
        pC = mass(q2.out[0]) + mass(q2.out[2])
        sigma = F(2*(N//3-K)//3 - pC, W)
        assert abs(sigma-F(2, 3)) <= F(3, 497)
        v = q2.halve(d, v)
        z = sigma*W - (mass(q2.out[0]) + mass(q2.out[2]) - pC)
        assert z.denominator == 1 and 0 <= 20*z <= 19*H
        delta = int(z)
        for p, c in a.items():
            count = min(c, delta//p.area)
            delta -= p.area*count
            v = q2.balance(p, 0, 0, count, v)
            q2.apply(p, 0, p.y, c-count)
        assert 0 <= delta <= b and abs(v) <= b
        deficits = [N//9 - mass(child) for child in q2.out]
        assert [(gap-K//3)*2 for gap in deficits] == [delta-v, -2*delta, delta+v]
        assert sum(deficits) == K and min(deficits) >= b
        for p, c in token.items():
            for j, cut in enumerate(((0, 0), (1, 0), (1, 1))):
                count = min(c, deficits[j])
                q2.apply(p, *cut, count)
                c -= count
                deficits[j] -= count
            assert c == 0
        for j, child in enumerate(q2.finish(t-1, g, stats)):
            result[str(i)+str(j)] = endpoint(child, t-2, True, stats)
    stats["few"] += 1
    return result
