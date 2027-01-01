"""Critical support. A fast exact arm, necessary gates and a word constructor.

The only outside input to the constructor is a saturated protected strategy.
For the examples below it is supplied by elementary slot transfers. See
the paper for existence in general and criteria.py for a finite fallback.
Use positive rows only. Retain an index map when removing zero entries.
"""
from collections import Counter
from itertools import product
from math import comb
import criteria as C


def data(k, a):
    C.check(k, a)
    d = k//2
    if k < 10 or d >= len(a).bit_length() or len(a) != (2 << d)+1 or not all(a):
        raise ValueError("need k >= 10 and exactly 2^(floor(k/2)+1)+1 positive rows")
    h = 1 << d
    x = C.part(a)
    U = C.V(k, d+1)
    l = max(h, sum(y > U for y in x))
    e = C.H(k, l)-sum(x[:l])
    z = [U-y for y in reversed(x[l:])]
    # With no tail the jump W is already included in H(k,l). Equation (13.3) does not apply.
    cuts = [] if l == len(x) else [
        (j, e+sum(z[:(h >> j)+1]), comb(k-j, d+1-j))
        for j in range(1, 2+(k % 2 == 0))]
    return x, d, h, U, l, e, z, cuts


def fast(k, a):
    """None always needs a separate decision. No tail means no numerical gates."""
    x, d, h, U, l, e, z, cuts = data(k, a)
    bad = C.violation(k, x)
    if bad:
        return False, ("prefix", bad)
    if l == len(x):
        return None, ("general rule required", cuts)
    for depth, got, need in cuts:
        if got < need:
            return False, ("pure", depth, got, need)
    if l == h:
        return True, ("protected", cuts)
    if x[-1] <= C.g(k, len(x)):
        return True, ("append", x[-1])
    return None, ("general rule required", cuts)


def _reverse_tables(h):
    """Three frontiers from Section 17. Reverse the root pure order relative to the mixed one."""
    ids = list(range(2*h+1))

    def slots(order):
        return [(i, j) for j, i in enumerate(order, 1)]

    root = {"0": slots(ids[::-1][::2]), "2": slots(ids[::-1][1::2])}
    yield {**root, "1": slots(ids)}
    order = ids.copy()
    order[h-1], order[h] = order[h], order[h-1]
    yield {**root, "11": slots(order), "10": slots(ids[::2]), "12": slots(ids[1::2])}

    # In the mixed child, first put row h+1 into the equal-width slot 2h.
    # Expand along its common pure-prefix path with row h; swap the last two slots.
    order = ids.copy()
    order[h], order[2*h-1] = order[2*h-1], order[h]
    ans, v = root.copy(), "1"
    for _ in range(h.bit_length()-1):
        ans[v+"1"] = slots(order)
        ans[v+"0"] = slots(order[::2])
        v += "2"
        order = order[1::2]
    assert order == [h-1, h]
    ans[v] = slots(order[::-1])
    yield ans


def boundary_table(k, a):
    """Try the Section 17 certificates near the empty tail. A miss has no negative force."""
    x, _, h, _, l, _, _, _ = data(k, a)
    if l < 2*h:
        return None
    for T in _reverse_tables(h):
        _, loads = C.verify_table(k, [1]*len(x), T)
        order = C.labels(loads)
        if any(loads[i] < need for i, need in zip(order, x)):
            continue
        remap = dict(zip(order, C.labels(a)))
        result = {v: [(remap[i], j) for i, j in pairs] for v, pairs in T.items()}
        C.verify_table(k, a, result)
        return result
    return None


def decide(k, a):
    out, _ = fast(k, a)
    if out is not None:
        return out
    if boundary_table(k, a) is not None:
        return True
    return C.solve(k, a) is not None


def bound(r, q):
    s = r-q
    if not s or q <= s:
        return (1 << (q-1))+1
    if s == 1:
        return 3
    if s == 2:
        return min(2*q-1, 9)
    b = 1 << (s-1)
    return 1+(7*b//4 if q == s+1 else 11*b//4 if q == s+2 else 4*b)


def split(z, need, p, t, second=False):
    """Take need on <= p labels, leave <= t. z descending (value, label)."""
    m = len(z)
    assert need <= sum(x for x, _ in z[:p])
    r0 = max(m-t, 0)
    bag = set(range(m-r0, m))
    fixed = set()
    if second:
        # Here m=4u+1, p=t=2u+1.
        u = (p-1)//2
        fixed = set(range(m-u, m))
    total = sum(z[i][0] for i in bag)
    assert total <= need and r0 < p
    while True:
        fill = [i for i in range(m) if i not in bag][:p-r0]
        if total+sum(z[i][0] for i in fill) >= need:
            break
        old, new = max(bag-fixed), fill[0]
        if second and new > old:
            # No improving exchange with the lock in place.
            u = (p-1)//2
            assert fixed == set(range(m-u, m))
            bag = set(range(u+1)) | set(range(m-u+1, m))
            fixed = set(range(u+1))
            total = sum(z[i][0] for i in bag)
            assert total < need
            continue
        assert new < old
        bag.remove(old)
        bag.add(new)
        total += z[new][0]-z[old][0]
    y = [x if i in bag else 0 for i, (x, _) in enumerate(z)]
    for i in fill:
        y[i] = min(z[i][0], need-total)
        total += y[i]
    assert total == need
    return {lab: b for b, (_, lab) in zip(y, z) if b}


def plan(r, q, values):
    """Map every q-subset of positions to its loss label."""
    z = sorted(((v, i) for i, v in values.items() if v), reverse=True)
    assert all(v >= 1 for v, _ in z) and sum(v for v, _ in z) == comb(r, q)
    if r < q:
        return {}
    if r == q:
        return {tuple(range(q)): z[0][1]}
    if q == 1:
        assert len(z) <= 2
        return {(i,): x for i, x in enumerate(lab for v, lab in z for _ in range(v))}
    A = comb(r-1, q-1)
    p = bound(r-1, q-1)
    t = bound(r-1, q)
    if len(z) <= bound(r, q):
        w = split(z, A, p, t)
    else:
        assert r in (2*q-1, 2*q-2)
        slots = (1 << (q-1))+1
        z += [(0, -i-1) for i in range(slots-len(z))]
        p = (1 << (q-2))+1
        assert t >= p
        w = split(z, A, p, p, second=(r == 2*q-2))
        if r == 2*q-2:
            assert sum(sorted(w.values(), reverse=True)[:(1 << (q-3))+1]) >= comb(r-2, q-2)
    left = {i: v-w.get(i, 0) for v, i in z if v > w.get(i, 0)}
    first = plan(r-1, q-1, w)
    rest = plan(r-1, q, left)
    out = {(0,)+tuple(i+1 for i in J): x for J, x in first.items()}
    out.update({tuple(i+1 for i in J): x for J, x in rest.items()})
    return out


def prepare(k, a):
    """Return the protected lengths by sorted row index and the loss plan."""
    x, d, h, U, l, e, z, cuts = data(k, a)
    if l != h or not fast(k, a)[0]:
        raise ValueError("outside the accepted protected case")
    W = comb(k, d+1)
    e = min(e, W)
    head = list(x[:h])
    remaining = C.H(k, h)-e-sum(head)
    # Raise a shortest row, in batches up to the next water level.
    while remaining:
        low = min(head)
        group = [i for i, y in enumerate(head) if y == low]
        gap = min((y-low for y in head if y != low), default=remaining)
        b = min(remaining, gap*len(group))
        delta, rem = divmod(b, len(group))
        for j, i in enumerate(group):
            head[i] += delta+(j < rem)
        remaining -= b
    n = len(a)
    protected = dict(enumerate(head))
    protected[n-1] = U+e
    assert not C.violation(k, list(protected.values()))
    z[0] += e
    loss = {}
    for i, v in enumerate(z):
        loss[n-1-i] = min(v, W)
        W -= loss[n-1-i]
    assert W == 0
    return protected, plan(k, d+1, loss)


def example_protected(k, lengths):
    """Direct construction for g_1,...,g_(h-1),g_h-e,U+e."""
    h = 1 << (k//2)
    e = C.g(k, h)-lengths[h-1]
    P = {i: list(C.slot_words(k, i+1)) for i in range(h)}
    P[2*h] = list(C.slot_words(k, 2*h))
    adjusted = []
    for w in P[h-1]:
        if e > 0 and k-w.count("1") == k//2:
            P[2*h].append(w)
            e -= 1
        else:
            adjusted.append(w)
    P[h-1] = adjusted
    if {i: len(ws) for i, ws in P.items()} != lengths:
        raise ValueError("supply the protected strategy for these lengths")
    return P


def overlay(r, q, P, free, loss):
    """P is a dict of word lists. loss=None denotes a light, full branch."""
    m = len(P)+len(free)
    assert m == (1 << q)+(loss is not None)
    assert sum(map(len, P.values())) == C.H(r, len(P))
    if r < q:
        assert not loss
        return {**P, **{i: [] for i in free}}
    if q == 0:
        if loss is None:
            if P:
                return P
            return {next(iter(free)): ["".join(w) for w in product("01", repeat=r)]}
        victim = loss[()]
        u = sorted(free)
        if not P:
            return {i: ["".join(w) for w in product(pair, repeat=r)
                        if i != victim or "1"*r != "".join(w)]
                    for i, pair in zip(u, ("01", "12"))}
        i, ws = next(iter(P.items()))
        filler = []
        for j in range(r):
            pure = {w[j] for w in ws if w[:j] == "1"*j and w[j] != "1"}
            assert len(pure) == 1
            c = "2" if "0" in pure else "0"
            filler.extend("1"*j+c+"".join(w) for w in product("01", repeat=r-j-1))
        if i == victim:
            ws = [w for w in ws if w != "1"*r]
            filler.append("1"*r)
        else:
            assert victim == u[0]
        return {i: ws, u[0]: filler}

    child = {c: {} for c in "012"}
    for i, ws in P.items():
        child["1"][i] = []
        for w in ws:
            child[w[0]].setdefault(i, []).append(w[1:])
    mixed = pure = None
    if loss is not None:
        mixed = {tuple(j-1 for j in J): lab for J, lab in loss.items() if J[0] != 0}
        pure = {tuple(j-1 for j in J[1:]): lab for J, lab in loss.items() if J[0] == 0}
    S = set(pure.values()) if pure is not None else set()
    forced = S.intersection(P)
    assert len(forced) <= 1
    first = next((c for c in "02" if forced and forced <= set(child[c])),
                 min("02", key=lambda c: len(child[c])))
    other = "2" if first == "0" else "0"
    slots = (1 << (q-1))+(pure is not None)-len(child[first])
    mandatory = S.intersection(free)
    assert len(mandatory) <= slots <= len(free)
    chosen = mandatory | set(sorted(free-mandatory)[:slots-len(mandatory)])
    out = {i: [] for i in set(P) | free}
    for c, f, b, L in (("1", free, q, mixed), (first, chosen, q-1, pure),
                       (other, free-chosen, q-1, None)):
        suffix = overlay(r-1, b, child[c], f, L)
        for i, ws in suffix.items():
            out[i].extend(c+w for w in ws)
    return out


def realize(k, a, P=None):
    """Supply P keyed by sorted 0-based positions including 2h for the donor."""
    protected, loss = prepare(k, a)
    if P is None:
        P = example_protected(k, protected)
    keys = sorted(protected)
    C.check_words(k, [protected[i] for i in keys], [P[i] for i in keys])
    if set(P) != set(keys):
        raise ValueError("protected keys")
    rows = overlay(k, k//2+1, P, set(range(len(a)))-set(keys), loss)
    out = [[] for _ in a]
    for i, label in enumerate(C.labels(a)):
        out[label] = rows[i][:a[label]]
    C.check_words(k, a, out)
    return out


def balanced(M, m):
    t, j = divmod(M, m)
    return [t+1]*j+[t]*(m-j)


def example(k, e=1, deletion=1):
    d, q = k//2, k//2+1
    h = 1 << d
    W, A, Q = (comb(k-j, q-j) for j in range(3))
    U = C.V(k, q)
    if k % 2:
        z = balanced(A-e, h//2+1)
    else:
        z = balanced(Q-e, h//4+1)+balanced(A-Q, h//4)
    z += balanced(W-A, h//2)
    z[0] += deletion
    head = [C.g(k, i) for i in range(1, h+1)]
    head[-1] -= e
    return head+[U-b for b in sorted(z)]


def delayed(k):
    if k < 12 or k % 2:
        raise ValueError("even k >= 12 required")
    d, q = k//2, k//2+1
    h = 1 << d
    W, A, Q = (comb(k-j, q-j) for j in range(3))
    U = C.V(k, q)
    big = balanced(A, h//2+1)
    small = balanced(W-A, h//2)
    delta = Q-sum(big[:h//4+1])
    assert min(big) >= max(small) and delta > 0
    return [C.g(k, i) for i in range(1, h+1)]+[U-v for v in sorted(big+small)], delta


if __name__ == "__main__":
    import sys
    k, *a = map(int, sys.argv[1:])
    print(fast(k, a))
