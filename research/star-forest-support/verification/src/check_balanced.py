"""Balanced tight heads of sizes 6, 12, 24. Exact integer proof by suffix pruning."""
from functools import cache
from math import comb, lcm

G = {
    (3, 6): [(1, 3, 5)],
    (4, 12): [(1, 3, 5, 7, 9, 11), (1, 3, 5, 7, 11, 12)],
    (5, 12): [(1, 3, 5, 7, 9, 11), (1, 3, 5, 8, 9, 11)],
    (5, 24): [(1, 3, 5, 8, 9, 11, 13, 15, 17, 19, 21, 23),
              (1, 3, 5, 8, 9, 11, 13, 15, 19, 21, 22, 23),
              (1, 3, 5, 7, 11, 13, 14, 15, 17, 19, 21, 23),
              (1, 3, 5, 7, 9, 13, 14, 15, 17, 19, 21, 23)],
    (6, 24): [(1, 3, 5, 6, 12, 13, 14, 16, 17, 19, 21, 23),
              (1, 3, 5, 6, 11, 13, 15, 16, 17, 19, 21, 23),
              (1, 3, 5, 7, 9, 11, 13, 15, 19, 20, 21, 23),
              (1, 3, 5, 7, 9, 11, 13, 15, 17, 22, 23, 24)],
    (7, 24): [(1, 3, 5, 6, 10, 12, 14, 16, 17, 19, 21, 23)]
}


def capacity(k, i):
    return sum(comb(k, j) * min(i, 1 << j) for j in range(k + 1))


def masks(indices):
    out = [0]
    for i in sorted(indices):
        out.append(out[-1] | (1 << (i - 1)))
    return out


def prove(k, n, groups):
    scale = lcm(*range(1, n + 1))
    root = [capacity(k, i) for i in range(n + 1)]
    child = [capacity(k - 1, i) for i in range(n + 1)]
    rows = set(range(1, n + 1))
    failure = []
    for group in groups:
        assert len(group) == len(set(group)) == n // 2 and set(group) <= rows
        failure.append([(a | b, child[r] + child[t] + child[r + t] + 1)
                        for r, a in enumerate(masks(group))
                        for t, b in enumerate(masks(rows.difference(group)))])

    @cache
    def support(mask, length):
        """Return breakpoints and drop of slope of a concave majorant, scaled."""
        p = [(mask & ((1 << i) - 1)).bit_count() for i in range(length + 1)]
        hull = []
        for c in range(length + 1):
            while len(hull) >= 2:
                a, b = hull[-2:]
                if (p[b] - p[a]) * (c - b) > (p[c] - p[b]) * (b - a):
                    break
                hull.pop()
            hull.append(c)
        breaks = []
        slope = scale
        for a, b in zip(hull, hull[1:]):
            value = scale * (p[b] - p[a]) // (b - a)
            assert 0 <= value <= slope
            assert all(scale * (p[i] - p[a]) <= (i - a) * value
                       for i in range(a, b + 1))
            if a:
                breaks.append((a, slope - value))
            slope = value
        breaks.append((length, slope))
        return breaks

    visits = [0] * (n + 1)

    def recurse(length, lower, total, need):
        visits[length] += 1
        assert length > 0, "uncovered integer input"
        bounds = [min(root[i], total - (length - i) * lower)
                  for i in range(length + 1)]
        assert bounds[0] == 0
        remaining = []
        for group in need:
            viable = [(s, r) for s, r in group
                      if sum(w * bounds[i] for i, w in support(s, length))
                      >= scale * r]
            if not viable:
                return
            remaining.append(viable)
        for x in range(max(lower, total - root[length - 1]), total // length + 1):
            adjusted = [[(s, r - ((s >> (length - 1)) & 1) * x)
                         for s, r in g] for g in remaining]
            recurse(length - 1, x, total - x, adjusted)

    recurse(n, 0, root[n], failure)
    print(k, n, len(groups), sum(map(len, failure)), sum(visits),
          next(i for i, v in enumerate(visits) if v))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("assertions must be enabled")
    print("budget size groups cuts suffix_nodes min_prefix")
    for params, choices in G.items():
        prove(*params, choices)

