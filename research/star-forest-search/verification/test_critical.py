"""Small exact arithmetic, pattern plans, and positive/negative examples."""
from collections import Counter
from itertools import combinations
from math import comb
from random import Random
import criteria as C
import critical as K


def verify_pattern(r, q, values, P):
    assert set(P) == set(combinations(range(r), q))
    assert Counter(P.values()) == Counter(values)
    groups = {}
    for J, label in P.items():
        for j in range(1, q+1):
            groups.setdefault(J[:j], set()).add(label)
    for J, colors in groups.items():
        assert len(colors) <= (1 << (q-len(J)-1))+1 if len(J) < q else len(colors) == 1


def random_z(rng, total, s):
    b = [0]+sorted(rng.randrange(total+1) for _ in range(s-1))+[total]
    return [j-i for i, j in zip(b, b[1:])]


def delay_check(k):
    a, delta = K.delayed(k)
    x, d, h, U, l, e, z, cuts = K.data(k, a)
    m, p = h//2, h//2+1
    assert cuts[0][1] == cuts[0][2] and cuts[1][1]-cuts[1][2] == -delta
    assert not C.violation(k, x)
    # Explicit labeled cut on canonical head, mixed and small/large pure.
    b = [C.g(k-1, i+1) for i in range(h)]
    c = [C.g(k-1, i//2+1) for i in range(h)]
    b += [C.V(k-1, d+1)]*p+[C.V(k-1, d+1)-v for v in z[p:]]
    c += [C.V(k-1, d)-v for v in z[:p]]+[C.V(k-1, d)]*m
    assert [u+v for u, v in zip(b, c)] == list(x[:h])+[U-v for v in z]
    assert not C.violation(k-1, b)
    assert not C.violation(k-1, c[:h:2]+c[h:h+p])
    assert not C.violation(k-1, c[1:h:2]+c[h+p:])
    assert K.fast(k, a) == (False, ("pure", 2, cuts[1][1], cuts[1][2]))
    for i in (0, h-1, h, len(x)-1):
        t = a.copy()
        t[i] -= delta-1
        assert K.fast(k, t)[0] is False
    return delta


def run():
    rng = Random(501)
    trials = 0
    for q in range(1, 10):
        for r in range(q, min(15, 2*q+4)):
            M = comb(r, q)
            b = K.bound(r, q)
            assert b <= (1 << (q-1))+1
            for x in [K.balanced(M, b)]+[random_z(rng, M, rng.randrange(1, b+1)) for _ in range(8)]:
                values = dict(enumerate(x))
                verify_pattern(r, q, values, K.plan(r, q, values))
                trials += 1
    print("general loss plans", trials)
    trials = branches = 0
    for k in range(10, 16):
        q, h = k//2+1, 1 << (k//2)
        M, A, Q = [comb(k-j, q-j) for j in range(3)]
        for i in range(35):
            if i < 15:
                z = K.balanced(M, h+1)
                for _ in range(i*3):
                    s, t = rng.sample(range(h+1), 2)
                    x = rng.randrange(z[s]+1)
                    z[s] -= x
                    z[t] += x
            else:
                z = random_z(rng, M, h+1)
            z.sort(reverse=True)
            if sum(z[:h//2+1]) < A or (not k % 2 and sum(z[:h//4+1]) < Q):
                continue
            if sum(bool(v) for v in z) > K.bound(k, q):
                branches += 1
            values = dict(enumerate(z))
            verify_pattern(k, q, values, K.plan(k, q, values))
            trials += 1
    assert branches > 0
    print("critical loss plans", trials, "outside generic bound", branches)
    for k in (10, 11, 12):
        a = K.example(k)
        rng.shuffle(a)
        assert K.fast(k, a)[0] is True
        words = K.realize(k, a)
        x, d, h, U, l, e, z, cuts = K.data(k, a)
        assert e == 1 and sum(a) == C.H(k, len(a))-1
        print("words", k, len(a), C.check_words(k, a, words), "cuts", cuts)
    for k in (12, 14, 16, 18, 20, 22):
        delta = delay_check(k)
        print("one-round compatible, two-round impossible", k, "delta", delta)
    # The analytic arm does not issue an unlimited positive beyond its range.
    a = K.example(10)
    a[31] -= 20
    a[32] = C.g(10, 33)+1
    assert not C.violation(10, a) and K.fast(10, a)[0] is None
    # A different protected strategy, using the other pure direction for the donor.
    k = 10
    a = K.example(k, e=0, deletion=0)
    lengths, _ = K.prepare(k, a)
    P = K.example_protected(k, lengths)
    donor = len(a)-1
    assert lengths[donor] == C.g(k, 33)
    P[donor] = list(C.slot_words(k, 33))
    C.check_words(k, a, K.realize(k, a, P))
    print("guard and alternative protected strategy pass")
