"""Exact compressed replay of the three-query construction, using Python 3.10+."""
# Graph keys are (short, long); values count disjoint copies.
# Counts are exact integers. Each member of a batch can be queried
# separately; the batching is only for reproducing large populations.
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction as Q
from math import ceil, floor
from typing import NamedTuple


@dataclass(frozen=True)
class Rules:
    t: int

    def __post_init__(self):
        assert self.t >= 3 and self.q >= 10**4
        assert self.N**2 >= (100 * (self.t + 181))**2 * self.q**5

    @property
    def N(self):
        return 3**self.t

    @property
    def q(self):
        return Q(self.N, 2**self.t)

    @property
    def A(self):
        return floor(self.q)

    @property
    def R(self):
        return self.A * 36

    def test_fraction(self, u):
        assert Q(13, 20) <= u <= Q(17, 25)
        assert (u-Q(2, 3))**2 * self.q <= 1


class Piece(NamedTuple):
    a: int  # current short side
    b: int
    original_a: int
    original_b: int
    kind: str  # X special, R designated single, S original star, H early, L late

    @property
    def area(self):
        return self.a*self.b

    def smaller(self, u, v):
        return self._replace(a=min(u, v), b=max(u, v))


def weight(items):
    return sum(p.area*n for p, n in items.items())


def half(p):
    return p.a//2, p.b//2


def pure(p, xy):
    x, y = xy
    return x*y+(p.a-x)*(p.b-y)


def long_cut(p, u):
    return (0, p.b-floor(u*p.b)), (0, p.b-ceil(u*p.b))


def quintet(p, high):
    # Coordinates here are (short, long). The paper uses (long, short).
    a, b = p.a, p.b
    return [(1,1), (a-1,b-1), (a-1,1-high), (1,b-1), (a,high)]


class Split:
    """Actual counts and rectangle shapes in each answer. Equal copies are batched."""
    def __init__(self):
        self.bins = [Counter() for _ in range(3)]
        self.totals = [0]*3

    def place(self, p, xy, count, mark=None):
        x, y = xy
        a, b = p.a, p.b
        assert 0 <= x <= a and 0 <= y <= b and count >= 0
        parts = [(0, a-x, b-y), (1, x, b-y), (1, a-x, y), (2, x, y)]
        for index, (i, u, v) in enumerate(parts):
            if u*v*count:
                fragment = p.smaller(u, v)
                if index == mark:
                    assert u*v == 1 and p.kind == "X"
                    fragment = fragment._replace(kind="R")
                self.bins[i][fragment] += count
                self.totals[i] += u*v*count

    def five(self, p, high, count):
        # Copies 1, 2 and 4 provide the guaranteed single in answers 2, 0 and 1.
        tags = (3,0,None,1,None)
        for xy,tag in zip(quintet(p,high),tags):
            self.place(p,xy,count,tag)

    @property
    def skew(self):
        return self.totals[0]-self.totals[2]

    @property
    def pure_total(self):
        return self.totals[0]+self.totals[2]

    def orient(self, p, xy, count, paired=False):
        x, y = xy
        inv = p.a-x, p.b-y
        if paired:
            self.place(p, xy, count)
            self.place(p, inv, count)
            return
        # Execute the greedy orientation in batches. While the existing skew
        # dominates a single difference, favor the smaller side. Then alternate.
        gap = (p.a-x)*(p.b-y)-x*y
        before = self.skew
        if before*gap > 0:
            xy, inv = inv, xy
        lead = min(count, abs(before)//abs(gap)) if gap else 0
        n = lead+(count-lead+1)//2
        self.place(p, xy, n)
        self.place(p, inv, count-n)
        assert abs(self.skew) <= max(abs(before), abs(gap))

    def finish(self, n):
        assert self.totals == [n//3]*3 and n % 3 == 0
        assert all(weight(b) == n//3 for b in self.bins)
        return self.bins


def fit(split, choices, target, paired=False):
    """Each tuple is (piece, multiplicity, low query, high query, high kind)."""
    left = target - sum(c*pure(p, low) for p, c, low, _, _ in choices)
    assert left >= 0 and target <= sum(c*pure(p, high) for p,c,_,high,_ in choices)
    largest = 0
    for p, c, low, high, kind in choices:
        step = pure(p, high)-pure(p, low)
        assert step >= 0
        largest = max(largest, step)
        take = min(c, left//step) if step else 0
        left -= take*step
        split.orient(p, low, c-take, paired)
        split.orient(p._replace(kind=kind), high, take, paired)
    assert left == 0 or 0 < left < largest
    return left


def first(rules, graph, stats):
    assert sum(a*b*n for (a,b),n in graph.items()) == rules.N
    special, singles, pairs = Counter(), Counter(), Counter()
    needed = rules.R
    for (a,b), n in graph.items():
        assert 1 <= a <= b and a*b <= rules.q and n > 0
        p = Piece(a,b,a,b,"X")
        sets = min(n//5, needed)
        needed -= sets
        n -= 5*sets
        if sets:
            special[p] = sets
        if n % 2:
            singles[p] = 1
        if n//2:
            pairs[p._replace(kind="S" if a == 1 else "H")] = n//2
    assert needed == 0
    F = 5*weight(special)+weight(singles)
    assert F <= (rules.t+181) * rules.A**2
    assert (F*100)**2*rules.q <= rules.N**2
    assert 2*weight(pairs)+F == rules.N
    stats["unpaired_shapes"] += len(singles)
    stats["quintet_shapes"] += len(special)
    f = weight(special)
    tau = Q(rules.N//3-f, weight(pairs))
    rules.test_fraction(tau)
    split = Split()
    for p in singles:
        split.place(p, (0,p.b), 1)
    for kind in ("S","H"):
        cases = []
        M = 0
        for p, c in pairs.items():
            if p.kind != kind:
                continue
            M += p.area*c
            if kind == "S":
                low, high = long_cut(p, tau)
            else:
                low, high = half(p), (0,0)
                assert pure(p, low) == (p.area+1)//2
                assert pure(p, low)*9 <= 5*p.area
            cases.append((p,c,low,high,"S" if kind == "S" else "L"))
        deficit = fit(split, cases, tau*M, paired=True)
        assert deficit <= (1 if kind == "S" else rules.A)
    extra = rules.N//3-f-split.totals[0]
    assert split.skew == 0 and 0 <= extra <= rules.A+1 <= rules.R
    stats["positive_correction"] += int(extra > 0)
    stats["zero_correction"] += int(extra == 0)
    stats["largest_correction"] = max(stats["largest_correction"], extra)
    for p, n in special.items():
        add = min(n, extra)
        extra -= add
        for h,c in [(0,n-add),(1,add)]:
            split.five(p,h,c)
    assert extra == 0
    for answer, child in enumerate(split.bins):
        if answer == 1:
            assert not any(p.kind == "L" for p in child)
        assert sum(c for p,c in child.items() if p.kind == "R") == rules.R
    return split.finish(rules.N)


def later(rules, items, depth, stats):
    n = rules.N//3**(depth-1)
    assert depth in (2,3) and weight(items) == n
    K = rules.R if depth == 2 else 6*rules.A
    reserve, special, ordinary = Counter(), Counter(), Counter()
    left = K
    for p,c in items.items():
        if p.kind not in ("X","R"):
            ordinary[p] = c
            continue
        if p.kind == "R":
            assert p.area == 1
            r = min(left, c)
            if r:
                reserve[p] = r
            c -= r
            left -= r
        if c:
            special[p._replace(kind="X")] += c
    assert left == 0 and weight(reserve) == K
    split = Split()
    for p,c in special.items():
        split.orient(p, half(p), c)
    W = weight(ordinary)
    assert W == n-K-weight(special) > 0
    u = Q(2*(n-K)-3*split.pure_total, 3*W)
    rules.test_fraction(u)
    if depth == 2:
        early, H, L, pL = [], 0, 0, 0
        for p,c in ordinary.items():
            if p.kind == "L":
                L += c*p.area
                pL += c*pure(p, half(p))
                split.orient(p,half(p),c)
            if p.kind == "H":
                H += c*p.area
                early.append((p,c,(0,p.b),(0,0),"H"))
        assert 2*L <= 3*H and 2*pL >= L and 9*pL <= 5*L
        z = u*(H+L)-pL
        assert 0 <= z <= Q(19,20)*H
        early_gap = fit(split,early,z)
        assert early_gap <= rules.A
        stats["late_nonempty"] += int(L>0)
        stats["early_empty"] += int(H==0)
        stats["only_early_nonstars"] += int(L==0 and H>0)
    long = []
    target = 0
    for p,c in ordinary.items():
        if depth == 3 or p.kind == "S":
            long.append((p,c,*long_cut(p,u),p.kind))
            target += p.area*c
    gap = fit(split, long, u*target)
    assert gap**2 <= (1 if depth == 2 else floor(rules.q))
    D, v = Q(2*(n-K),3)-split.pure_total, split.skew
    assert 0 <= D <= 2*rules.A
    assert abs(v) <= floor(rules.q)
    needs = [n//3-s for s in split.totals]
    assert needs == [K//3+(D-v)/2,K//3-D,K//3+(D+v)/2]
    guaranteed = 10*rules.A if depth == 2 else 0
    assert min(needs) >= guaranteed and sum(needs) == K
    for p,c in reserve.items():
        for i,xy in enumerate([(0,0),(0,1),(1,1)]):
            take = min(c,needs[i])
            split.place(p,xy,take)
            c -= take
            needs[i] -= take
        assert c == 0
    assert not any(needs)
    return split.finish(n)


def replay(rules, graph, stats):
    stats["graphs"] += 1
    for child in first(rules, graph, stats):
        for node in later(rules, child, 2, stats):
            for leaf in later(rules, node, 3, stats):
                assert weight(leaf) == rules.N//27
                stats["leaves"] += 1
                for p in leaf:
                    assert p.a <= (p.original_a+1)//2
                    diff = 27*p.area-8*p.original_a*p.original_b
                    assert diff <= 0 or diff**2 <= (27*6)**2*rules.q
                    stats["leaf_classes"] += 1
