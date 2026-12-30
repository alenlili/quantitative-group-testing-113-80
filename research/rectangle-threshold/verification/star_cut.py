"""One deterministic query for a full star forest. See Lemma 3 in either paper.

Input lengths are indexed by actual stars. Output pairs (d, p) use the first
p leaves for the pure answer d. For d=0, select the other leaves only. For
d=2, select the center and the first p leaves. Recompute on the surviving
stars after each answer. Optional padding by single edges is external.
"""


def bound(t):
    """Sufficient bound for 3**t edges on at least 2**t nonempty stars."""
    if t < 0:
        raise ValueError("negative depth")
    if t < 3:
        return (1, 2, 4)[t]
    return 3**t // 2**t + 3


def _allocate(sizes, b, target, required, reserve):
    """Fill one pure branch, protecting a minimum number of mixed stars."""
    lower = [max(int(i < required), s - b) for i, s in enumerate(sizes)]
    upper = [min(b, s) for s in sizes]
    need = reserve - sum(s > b for s in sizes)
    for i, s in enumerate(sizes):
        if need <= 0:
            break
        if s <= b and s > lower[i]:
            upper[i] -= 1
            need -= 1
    if need > 0 or not sum(lower) <= target <= sum(upper):
        raise ArithmeticError("infeasible reservation")
    deficit = target - sum(lower)
    for i, high in enumerate(upper):
        increase = min(deficit, high - lower[i])
        lower[i] += increase
        deficit -= increase
    return lower


def star_cut(t, lengths):
    """Choose a query for a full positive-depth state in the lemma."""
    n = 2**t
    if (t < 1 or len(lengths) < n or sum(lengths) != 3**t
            or min(lengths) < 1 or max(lengths) > bound(t)):
        raise ValueError("outside the full-capacity star lemma")
    # During the small cases only, keep a list of original indices per group.
    order = sorted(range(len(lengths)), key=lengths.__getitem__, reverse=True)
    if t == 1:
        directions = [(0, 1), (2, 1)] + [(0, 0)] * (len(order) - 2)
        return [cut for _, cut in sorted(zip(order, directions))]

    sizes = [lengths[i] for i in order]
    if t <= 3:
        groups = [[i] for i in order]
        while len(sizes) > n:
            small = sizes.pop()
            joint = sizes.pop() + small
            members = groups.pop() + groups.pop()
            pos = 0
            while pos < len(sizes) and sizes[pos] >= joint:
                pos += 1
            sizes.insert(pos, joint)
            groups.insert(pos, members)

    if t == 2:
        pure = [2, 2, 1, 1]
    else:
        if t == 3 and sum(s > 1 for s in sizes) >= 5:
            reserve = (3, 1)
        else:
            reserve = (n // 4, n // 4)
        pure = [0] * len(sizes)
        for side in (0, 1):
            pure[side::2] = _allocate(sizes[side::2], bound(t - 1),
                                      3**(t - 1), n // 2, reserve[side])

    cuts = [None] * len(lengths)
    for j, p in enumerate(pure):
        d = 2 * (j % 2)
        if t >= 4:
            cuts[order[j]] = (d, p)
            continue
        # All real centers in a virtual star make the same choice.
        for i in groups[j]:
            take = min(p, lengths[i])
            cuts[i] = (d, take)
            p -= take
    return cuts
