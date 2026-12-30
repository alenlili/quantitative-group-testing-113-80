"""Exact queries on rectangles. A Counter always counts disjoint copies.

A rectangle is stored long side first (x, y). During a reduction we retain
its initial shorter side and its batch name. Neither affects the query rule.
Every operation records actual numbers of vertices selected on both sides.
"""
from collections import Counter
from typing import NamedTuple


class Rect(NamedTuple):
    x: int
    y: int
    origin: int
    batch: str

    @property
    def area(self):
        return self.x * self.y


def mass(g):
    return sum(p[0] * p[1] * c for p, c in g.items())


def subset(g, *names):
    return Counter({p: c for p, c in g.items() if p.batch in names})


def untag(g):
    result = Counter()
    for p, count in g.items():
        result[p.x, p.y] += count
    return result


def cap(t):
    if t < 0:
        raise ValueError("negative query budget")
    return (1, 2, 4)[t] if t < 3 else 3**t // 2**t + 3


def check_state(t, graph, tight=False):
    N, n = 3**t, 2**t
    assert mass(graph) == N and graph.total() >= n
    for (x, y), count in graph.items():
        assert x >= y >= 1 and count > 0 and x * y <= cap(t)
        if tight:
            assert x * y * n <= N


def endpoint(g, t, tight, stats):
    assert all(2 * p.y <= p.origin + 1 for p in g)
    graph = untag(g)
    check_state(t, graph, tight)
    stats["block_endpoints"] += 1
    return graph


def alternate(g):
    """Odd and even positions, including runs of equal-sized components."""
    sides = [Counter(), Counter()]
    i = 0
    for p in sorted(g, key=lambda p: p.area, reverse=True):
        c = g[p]
        sides[i][p] += (c + 1) // 2
        if c >= 2:
            sides[1-i][p] += c // 2
        i ^= c % 2
    assert sides[0].total() - sides[1].total() in (0, 1)
    assert 0 <= mass(sides[0]) - mass(sides[1]) <= max((p.area for p in g), default=0)
    return sides


class Query:
    def __init__(self):
        self.out = [Counter() for _ in range(3)]
        self.actions = []

    def apply(self, p, i, j, count, unit=None):
        """Use the same cut on count copies. unit specifies a designated product."""
        x, y = p.x, p.y
        assert count >= 0 and 0 <= i <= x and 0 <= j <= y
        if count == 0:
            return
        self.actions.append((p, i, j, count))
        products = [(0, x-i, y-j), (2, i, j), (1, i, y-j), (1, x-i, j)]
        for index, (answer, a, b) in enumerate(products):
            label = p.batch
            if unit == index:
                assert a*b == 1
                label = "unit"
            if a*b:
                block = Rect(max(a, b), min(a, b), p.origin, label)
                self.out[answer][block] += count

    def whole(self, g, answer):
        assert answer in (0, 1, 2)
        for p, c in g.items():
            self.apply(p, p.x if answer else 0, p.y if answer == 2 else 0, c)

    def balance(self, p, i, j, count, skew):
        """Batch the greedy orientation. On reaching a gap < delta, alternate."""
        x, y = p.x, p.y
        delta = (x-i) * (y-j) - i*j
        if delta < 0:
            i, j, delta = x-i, y-j, -delta
        lead = min(count, abs(skew) // delta) if delta else 0
        toward_smaller = lead + (count - lead + 1) // 2
        plus = count - toward_smaller if skew >= 0 else toward_smaller  # favor 2 on ties
        self.apply(p, i, j, plus)
        self.apply(p, x-i, y-j, count-plus)
        after = skew + (2*plus-count) * delta
        assert abs(after) <= max(delta, abs(skew))
        return after

    def halve(self, g, skew=0):
        for p, c in g.items():
            skew = self.balance(p, p.x//2, p.y//2, c, skew)
        return skew

    def finish(self, t, source, stats):
        """Independent accounting from side membership; ignore batch names only."""
        consumed = Counter()
        expected = [Counter() for _ in range(3)]
        for p, i, j, count in self.actions:
            assert isinstance(count, int) and count > 0
            assert isinstance(i, int) and isinstance(j, int)
            assert 0 <= i <= p.x and 0 <= j <= p.y
            consumed[p[:3]] += count
            for row, a in enumerate((p.x-i, i)):
                for col, b in enumerate((p.y-j, j)):
                    if a and b:
                        expected[row+col][max(a, b), min(a, b), p.origin] += count
        def counts(g):
            result = Counter()
            for p, c in g.items():
                assert c > 0
                result[p[:3]] += c
            return result
        assert consumed == counts(source)
        assert expected == [counts(g) for g in self.out]
        assert all(mass(g) == 3**(t-1) for g in self.out)
        stats["checked_queries"] += 1
        stats["batched_cuts"] += len(self.actions)
        return self.out
