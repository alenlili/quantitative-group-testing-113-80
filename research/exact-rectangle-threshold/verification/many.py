"""Section 3. Fill the two pure replies using the original stars."""
from collections import Counter
from fractions import Fraction as F
from math import ceil

from queries import Query, alternate, cap, endpoint, mass, subset


def allocate(q, stars, t, m, others, goals, stats):
    """Lemma 3. Assign directions before filling, pairing opposite count imbalances."""
    b, next_b = cap(t), cap(t-1)
    total = mass(stars)
    assert t >= 39 and total >= 25*b*b and 0 <= m <= min(2**t, stars.total())
    assert all(p.x <= b and p.y == 1 for p in stars)
    assert all(abs(3*goal - total) <= 9*b for goal in goals)
    columns = alternate(stars)
    marks = [(m+1)//2, m//2]
    if others[0] > others[1]:
        columns.reverse()
        marks.reverse()
    assert abs(others[0] - others[1]) <= 1
    for i, col in enumerate(columns):
        assert marks[i] + others[i] >= (m + sum(others)) // 2
        # The first m marks in the original order form a prefix of each column.
        pending = marks[i]
        pieces = []
        for p, c in col.items():
            forced = min(c, pending)
            pending -= forced
            for count, w in ((forced, 1), (c-forced, 0)):
                if count:
                    lo, hi = max(w, p.x//2), min(p.x, next_b)
                    assert lo <= hi
                    pieces.append((p, count, lo, hi, w))
        assert pending == 0
        low_sum = sum(c*lo for _, c, lo, _, _ in pieces)
        high_sum = sum(c*hi for _, c, _, hi, _ in pieces)
        assert 3*low_sum <= total-9*b and 3*high_sum >= total+9*b
        extra = goals[i] - low_sum
        for p, c, lo, hi, w in pieces:
            add = min(extra, c*(hi-lo))
            extra -= add
            # Divide the increment evenly within this run of identical entries.
            inc, rest = divmod(add, c)
            for k, copies in ((lo+inc, c-rest), (lo+inc+1, rest)):
                if copies:
                    assert w <= lo <= k <= hi and p.x-k <= (b+1)//2
                    assert (p.x-k) * 2**(t-1) < 3**(t-1)
                    q.apply(p, k if i else p.x-k, i, copies)
        assert extra == 0
    stats["fill_calls"] += 1
    return marks


def many(t, stars, nonstars, stats):
    N, n, b = 3**t, 2**t, cap(t)
    S, U = mass(stars), mass(nonstars)
    assert S >= 100*b*b and S + U == N
    slack = F(2*U, 3) - sum(c*((p.area+1)//2) for p, c in nonstars.items())
    early, late = Counter(), Counter()
    for p, c in nonstars.items():
        delta = p.area // 2
        take = min(c, slack//delta)
        slack -= take*delta
        if take:
            late[p._replace(batch="late")] += take
        if c > take:
            early[p._replace(batch="early")] += c-take
    assert 0 <= slack <= b
    e, l, m = early.total(), late.total(), min(n, stars.total())
    assert e+l+m >= n
    stats["first_both_odd"] += int(m % 2 == l % 2 == 1)
    q = Query()
    q.halve(early)
    J = mass(late)
    P = mass(q.out[0]) + mass(q.out[2])
    assert 3*J <= U <= 3*P and F(2*U, 3) - J - P == slack
    sides = alternate(late)
    counts = [side.total() for side in sides]
    for i, side in enumerate(sides):
        q.whole(side, 2*i)
    goals = [N//3 - mass(q.out[i]) for i in (0, 2)]
    assert all(2*abs(3*goal-S) <= 9*b for goal in goals)
    marks = allocate(q, stars, t, m, counts, goals, stats)
    first = q.finish(t, stars + nonstars, stats)
    result = {"1": endpoint(first[1], t-1, True, stats)}

    for i in (0, 1):
        g = first[2*i]
        old = subset(g, "star")
        assert mass(old) == goals[i] and old.total() >= marks[i]
        a, d = subset(g, "early"), subset(g, "late")
        H, L = mass(a), mass(d)
        assert a.total() == e and d.total() == counts[i] and L <= H+b
        assert abs(2*H-P) <= b and abs(2*L-J) <= b
        q2 = Query()
        q2.halve(d)
        z = 2*F(L+H, 3) - mass(q2.out[0]) - mass(q2.out[2])
        assert 4*H <= 6*z <= 5*H+b
        prefix, rest = Counter(), Counter()
        need = F(min(z, H))
        for p in sorted(a, key=lambda p: p.area):
            c = a[p]
            take = min(c, max(0, ceil(need/p.area)))
            if take:
                prefix[p] += take
                need -= p.area*take
            if c > take:
                rest[p] += c-take
        h = prefix.total()
        assert h >= (e+1)//2 and abs(mass(prefix)-z) <= b
        assert need <= 0 and (not prefix or need > -max(p.area for p in prefix))
        stats["z_above_H" if z > H else "full_prefix" if h == e else "proper_prefix"] += 1
        stats["second_both_odd"] += int(marks[i] % 2 == h % 2 == 1)
        q2.whole(rest, 1)
        portions = alternate(prefix)
        for j, side in enumerate(portions):
            q2.whole(side, 2*j)
        targets = [N//9 - mass(q2.out[j]) for j in (0, 2)]
        assert all(2*abs(3*goal-mass(old)) <= 9*b for goal in targets)
        sizes = [side.total() for side in portions]
        marked = allocate(q2, old, t-1, marks[i], sizes, targets, stats)
        assert 2*counts[i] + marks[i] + h >= n//2
        for j, child in enumerate(q2.finish(t-1, g, stats)):
            if j != 1:
                forced = counts[i] + sizes[j//2] + marked[j//2]
                assert child.total() >= forced >= n//4
            result[str(2*i)+str(j)] = endpoint(child, t-2, j == 1, stats)
    stats["many"] += 1
    return result
