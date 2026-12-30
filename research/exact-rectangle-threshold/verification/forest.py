"""Run the star recursion without listing exponentially many components."""
from queries import Query, Rect, alternate, cap, check_state, untag
from star_cut import star_cut


def fill_column(q, g, t, direction):
    """Section 5. Compress consecutive identical interval choices."""
    n, b, target = 2**t, cap(t-1), 3**(t-1)
    reserve = n//4
    pending = n//2
    runs = []
    for p, c in g.items():
        forced = min(c, pending)
        pending -= forced
        for count, u in ((forced, 1), (c-forced, 0)):
            if count:
                runs.append((p, count, max(u, p.x-b), min(p.x, b), u))
    assert not pending
    eligible = sum(c for p, c, _, _, u in runs if p.x > u)
    marked = sum(c for p, c, _, _, _ in runs if p.x > b)
    assert eligible >= reserve
    assert sum(c*min(p.x, b+1) for p, c, _, _, _ in runs) >= target+reserve
    need = max(0, reserve-marked)
    intervals = []
    for p, c, lo, hi, u in runs:
        take = min(need, c) if u < p.x <= b else 0
        if take:
            intervals.append((p, take, lo, hi-1))
            need -= take
        if c > take:
            intervals.append((p, c-take, lo, hi))
    assert not need
    extra = target - sum(c*lo for _, c, lo, _ in intervals)
    assert 0 <= extra <= sum(c*(hi-lo) for _, c, lo, hi in intervals)
    for p, c, lo, hi in intervals:
        assert lo <= hi
        change = min(extra, c*(hi-lo))
        extra -= change
        quotient, rem = divmod(change, c)
        for pure, copies in ((lo+quotient, c-rem), (lo+quotient+1, rem)):
            if copies:
                assert lo <= pure <= hi
                q.apply(p, pure if direction else p.x-pure, direction//2, copies)
    assert extra == 0


def next_forests(t, graph, stats):
    check_state(t, graph)
    assert t >= 1 and all(y == 1 for x, y in graph)
    stars = {Rect(x, y, 1, "star"): c for (x, y), c in graph.items()}
    q = Query()
    if t <= 3:
        order = [p for p, c in stars.items() for _ in range(c)]
        cuts = star_cut(t, [p.x for p in order])
        for p, (direction, pure) in zip(order, cuts, strict=True):
            q.apply(p, pure if direction else p.x-pure, direction//2, 1)
    else:
        for i, col in enumerate(alternate(stars)):
            fill_column(q, col, t, 2*i)
    answers = {}
    for answer, g in enumerate(q.finish(t, stars, stats)):
        child = untag(g)
        check_state(t-1, child)
        answers[str(answer)] = child
    stats["star_steps"] += 1
    return answers
