"""Boundary tests, including genuine positive certificates outside the sufficient subdomain of Theorem 20."""
from math import comb
import criteria as C
import critical as K


def two_marks(k):
    d, q = k//2, k//2+1
    h = 1 << d
    n = 2*h+1
    T = {}

    def put(v, order):
        T[v] = [(x, b) for b, x in enumerate(order, 1)]

    def one(v, order, swaps):
        mixed = list(order)
        for i, j in swaps:
            mixed[i], mixed[j] = mixed[j], mixed[i]
        put(v+"1", mixed)
        put(v+"0", order[::2])
        put(v+"2", order[1::2])

    order = list(range(n))
    one("1", order, [(h-1, h), (-3, -1)])
    left = order[::2]
    left[-4:] = left[-2:]+left[-4:-2]
    one("0", left, [(-2, -1)])
    put("2", order[1::2])
    a = [0]*n
    for v, rows in T.items():
        for i, slot in rows:
            a[i] += C.g(k-len(v), slot)
    return a, T


def threshold_fail(k):
    d, q = k//2, k//2+1
    h = 1 << d
    U = C.V(k, q)
    a = [C.g(k, i) for i in range(1, h+2)]
    a[-2] -= 1
    a[-1] += 1
    return a + [U-v for v in reversed(K.balanced(comb(k, q), h))]


def minority_donor():
    k, d = 10, 5
    h = 1 << d
    B = comb(k-1, d-1)
    W = comb(k, d+1)
    a = [C.g(k, i) for i in range(1, h+1)]
    a[-1] -= B
    a.extend(C.V(k, d+1)-v for v in reversed(K.balanced(W-B, h+1)))
    key = list(range(h))+[2*h]
    # The donor is on the h/2 side, along with h/2-1 head labels.
    order = {"1": key, "0": list(range(0, h-1, 2))+[h-1],
             "2": list(range(1, h-1, 2))+[2*h]}
    P = {i: [] for i in key}
    for v, rows in order.items():
        for slot, i in enumerate(rows, 1):
            P[i].extend(v+w for w in C.slot_words(k-1, slot))
    assert len(order["2"]) == h//2
    return C.check_words(k, a, K.realize(k, a, P))


def arithmetic():
    tested = 0
    for q in range(2, 101):
        for s in range(1, 101):
            r = q+s
            m = K.bound(r, q)
            p = K.bound(r-1, q-1)
            t = K.bound(r-1, q)
            assert m <= (1 << (q-1))+1
            assert m <= p+t-1 and m*q <= p*r and m*s <= t*r
            tested += 1
    # Rounding hazard in a discarded unproved stronger support bound.
    r, q, m, p = 30, 16, 29697, 15838
    W, A = comb(r, q), comb(r-1, q-1)
    top = W//m*p+min(W % m, p)
    assert top < A and K.bound(r, q) < m
    print("integer bound checks", tested, "rounding stress", (m, p, top, A),
          "actual concentration bound", K.bound(r, q))


def run():
    arithmetic()
    for k in (10, 11, 12):
        a, T = two_marks(k)
        assert not C.violation(k, a)
        x, d, h, U, l, e, z, cuts = K.data(k, a)
        assert l == h+1 and x[-1] > C.g(k, len(a)) and sum(a) == C.H(k, len(a))
        assert sum(z[:2]) < comb(k, d+1) and e == 0
        assert K.fast(k, a)[0] is None
        marks, load = C.verify_table(k, a, T)
        assert load == a and marks == ["0", "1"]
        assert C.check_words(k, a, C.expand(k, a, T)) == sum(a)
        print("outside fast positive arm", k, "slots", sum(map(len, T.values())),
              "marks", marks, "nonzero tail losses", z[:4])
    for k in (10, 12, 13):
        bad = threshold_fail(k)
        assert not C.violation(k, bad)
        status, why = K.fast(k, bad)
        assert status is False and why[0] == "pure"
        print("outside fast positive arm", k, "negative", why)
    print("protected donor on smaller side", minority_donor())
    a, delta = K.delayed(12)
    a[-1] -= delta
    assert K.fast(12, a)[0] is True
    print("exact repair by deleting", delta, "verified words",
          C.check_words(12, a, K.realize(12, a)))
