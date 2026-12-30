"""Finite checks of the construction in star_cut.py. Python 3.10+, no -O."""

from collections import Counter
from random import Random

from star_cut import star_cut


def cap(t):
    # Compute independently of bound() in the construction.
    return (1, 2, 4)[t] if t <= 2 else (3**t + 3 * 2**t) // 2**t


def states(total, hi, minimum):
    """Enumerate positive integer partitions, using multiplicities."""
    if total < minimum:
        return
    if hi == 1:
        yield (1,) * total
        return
    for count in range(total // hi + 1):
        for tail in states(total - hi * count, hi - 1, minimum - count):
            yield (hi,) * count + tail


def state_counts(t):
    """Count the same states independently with an integer generating series."""
    N = 3**t
    rows = [[0] * (N + 1) for _ in range(N + 1)]
    rows[0][0] = 1
    for size in range(1, cap(t) + 1):
        for total in range(size, N + 1):
            for count in range(1, total + 1):
                rows[total][count] += rows[total - size][count - 1]
    return sum(rows[N][2**t:])


def check_state(t, lengths):
    assert len(lengths) >= 2**t and sum(lengths) == 3**t
    assert 1 <= min(lengths) <= max(lengths) <= cap(t)


def check_vector(t, lengths):
    """Verify all three actual successor length lists without expanding leaves."""
    cuts = star_cut(t, lengths)
    children = [[], [], []]
    for s, (d, p) in zip(lengths, cuts, strict=True):
        assert d in (0, 2) and 0 <= p <= s
        if p:
            children[d].append(p)
        if s > p:
            children[1].append(s - p)
    for child in children:
        check_state(t - 1, child)


def check_tree(t, lengths, stats):
    """Build actual vertex queries. Give each surviving edge its own transcript."""
    # Negative center labels and positive leaf labels are disjoint.
    stars = {}
    start = 1
    for i, s in enumerate(lengths, 1):
        stars[-i] = tuple(range(start, start + s))
        start += s
    real = start - 1
    for i in range(real + 1, 3**t + 1):
        stars[-len(stars) - 1] = (i,)
    transcripts = {}

    def walk(remaining, forest, prefix):
        sizes = [len(leaves) for leaves in forest.values()]
        check_state(remaining, sizes)
        if not remaining:
            leaf = next(iter(forest.values()))[0]
            assert leaf not in transcripts
            transcripts[leaf] = prefix
            return
        stats["queries"] += 1
        cuts = star_cut(remaining, sizes)
        selected = set()
        for (center, leaves), (d, p) in zip(forest.items(), cuts, strict=True):
            assert d in (0, 2) and 0 <= p <= len(leaves)
            if d == 2:
                selected.add(center)
                selected.update(leaves[:p])
            else:
                selected.update(leaves[p:])
        parts = [{}, {}, {}]
        for center, leaves in forest.items():
            for leaf in leaves:
                answer = (center in selected) + (leaf in selected)
                parts[answer].setdefault(center, []).append(leaf)
        for answer, subforest in enumerate(parts):
            walk(remaining - 1, subforest, 3 * prefix + answer)

    walk(t, stars, 0)
    assert set(transcripts) == set(range(1, 3**t + 1))
    assert set(transcripts.values()) == set(range(3**t))
    assert len({transcripts[i] for i in range(1, real + 1)}) == real
    stats["trees"] += 1
    stats["edge_paths"] += len(transcripts)


def stress_states(t, rng):
    N, n, B = 3**t, 2**t, cap(t)
    yield [1] * N
    # The main theorem calls at floor(q), which itself ensures enough stars.
    q_floor = N // n
    whole, tail = divmod(N, q_floor)
    yield [q_floor] * whole + ([tail] if tail else [])
    whole, tail = divmod(N - n, B - 1)
    yield [B] * whole + [1 + tail] + [1] * (n - whole - 1)
    stars = []
    remaining = N
    while remaining:
        s = rng.randint(1, min(B, remaining))
        stars.append(s)
        remaining -= s
    if len(stars) < n:
        # Split off excess leaves until there are enough centers.
        for i in range(len(stars)):
            extra = min(stars[i] - 1, n - len(stars))
            stars[i] -= extra
            stars.extend([1] * extra)
            if len(stars) == n:
                break
    yield stars


def check_stars():
    if not __debug__:
        raise RuntimeError("Run without -O")
    for t in range(4, 257):
        n, N, B, b = 2**t, 3**t, cap(t), cap(t - 1)
        assert 3 * b * (N - B) >= 2 * N * B
        assert 2 * (N - B) >= n * B
        assert b + 1 <= B and 3 * b >= 2 * B + 1
        assert n * (B + 2) <= 2 * N and B <= n
    counts = []

    stats = Counter()
    rng = Random(11380)
    for t in range(1, 5):
        count = 0
        for sizes in states(3**t, cap(t), 2**t):
            check_vector(t, sizes)
            if t <= 3:
                shuffled = list(sizes)
                rng.shuffle(shuffled)
                check_tree(t, shuffled, stats)
            count += 1
        assert count == state_counts(t)
        counts.append(count)

    padded = 0
    for t in range(4):
        for total in range(3**t):
            for sizes in states(total, 3**t // 2**t, 0):
                check_tree(t, sizes, stats)
                padded += 1
    for t in range(4, 11):
        for sizes in stress_states(t, rng):
            rng.shuffle(sizes)
            check_tree(t, sizes, stats)
    return {"full_lists_t1_to_t4": counts, "subcapacity_lists": padded,
            "trees_per_depth_t4_to_t10": 4, "inequality_range": [4, 256], **stats}
