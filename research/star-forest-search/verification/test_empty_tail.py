"""Regression for l=n, l=2h and the fallback from Theorem 20 to Theorem 1."""
from math import comb
from unittest.mock import patch
import critical as K
import criteria as C
from test_boundary import two_marks, threshold_fail


def width(r, i):
    return sum(comb(r, j) for j in range(r+1) if 1 << j >= i)


def profile(k, shift, delete=0):
    """Closed formula, independent of slot ordering in the implementation."""
    h = 1 << (k//2)
    n = 2*h+1
    return [width(k-1, i)+width(k-1, (n+2-i)//2)
            +shift*((i == h+1)-(i == h))-delete*(i == 1)
            for i in range(1, n+1)]


def regression(k, full):
    d = k//2
    h, n = 1 << d, (2 << d)+1
    U = width(k, h+1)
    W = comb(k, d+1)
    H = sum(width(k, i) for i in range(1, n+1))
    for shift in (0, 1, comb(k-2, d)):
        for delete in (0, 1):
            a = profile(k, shift, delete)
            assert sum(a) == H-delete and min(a) >= U
            if delete:
                a.reverse()
            assert not C.violation(k, a)
            _, _, _, _, l, e, z, cuts = K.data(k, a)
            if shift:
                assert l == n and e == delete and not z and not cuts
                assert min(a) >= U+1 and (shift != 1 or min(a) == U+1)
            else:
                assert l == n-1 and e == W+delete and min(a) == U
                assert z == [0] and len(cuts) == 1+(k % 2 == 0)
                assert all(b == e and b >= c for _, b, c in cuts)
            assert K.fast(k, a)[0] is None
            try:
                K.prepare(k, a)
            except ValueError:
                pass
            else:
                raise AssertionError("outside the constructive domain of Theorem 20")
            table = K.boundary_table(k, a)
            assert table is not None
            marks, loads = C.verify_table(k, a, table)
            expected = [""] if not shift else (["1"+"2"*(d-1)] if shift == 1 else ["1"])
            assert marks == expected and sum(loads) == H
            assert sum(y-v for y, v in zip(loads, a)) == delete
            assert K.decide(k, a) is True
            if full:
                assert C.check_words(k, a, C.expand(k, a, table)) == H-delete
                print("checked words", k, "shift", shift, "deleted", delete,
                      "mass", H-delete, "min", min(a), "U", U, "marks", marks)
    a = profile(k, 0)
    a[h] -= 1
    assert min(a) == U-1 and K.data(k, a)[4] == n-1
    assert K.fast(k, a)[0] is None and K.decide(k, a)
    a[h] = U-W
    assert K.fast(k, a) == (True, ("append", U-W)) and K.decide(k, a)
    a = profile(k, 1)
    a[0] += 1
    ok, why = K.fast(k, a)
    assert min(a) > U and ok is False and why[0] == "prefix" and not K.decide(k, a)


def dispatch(k, a, l):
    # Intercept at the actual solver boundary, without allocating the 65-row domain.
    assert K.data(k, a)[4] == l and not C.violation(k, a)
    assert K.fast(k, a)[0] is None and K.boundary_table(k, a) is None

    class GeneralSolverReached(Exception):
        pass

    with patch.object(C, "solve", side_effect=GeneralSolverReached) as probe:
        try:
            K.decide(k, a)
        except GeneralSolverReached:
            probe.assert_called_once_with(k, a)
        else:
            raise AssertionError("skipped the fallback")
    print("unmatched l", l, "reached general solver (dispatch only)")


def run():
    for k, a in ((9, [1]*33), (10, [1]*64), (10, [1]*66),
                 (10, [1]*64+[0]), (10**20, [1])):
        try:
            K.fast(k, a)
        except ValueError:
            continue
        raise AssertionError("wrong critical domain")
    # Fail immediately on a routing regression instead of building a large DP.
    with patch.object(C, "solve", side_effect=AssertionError("unexpected full table")):
        for k in range(10, 19):
            regression(k, k <= 12)
        for k in (10, 11, 12):
            a = K.example(k)
            assert K.fast(k, a)[1][0] == "protected" and K.decide(k, a)
        for k in (10, 12, 13):
            assert not K.decide(k, threshold_fail(k))
        for k in (12, 14):
            assert not K.decide(k, K.delayed(k)[0])
    print("empty and one-row tail boundaries pass k=10..18")
    k = 10
    H = sum(width(k, i) for i in range(1, 66))
    U = width(k, 33)
    dispatch(k, K.balanced(H, 65), 65)
    dispatch(k, K.balanced(H-U, 64)+[U], 64)
    dispatch(k, two_marks(k)[0], 33)
