"""Cross-check on tiny states by exhaustive enumeration, separate from proofs."""
from itertools import product, combinations
from math import comb
from random import Random
import criteria as C


def direct(b, f, h, private, cap):
    best = cap+1
    for x in product(*[(0, v) if private else range(v+1) for v in b]):
        y = tuple(z-w for z, w in zip(b, x))
        best = min(best, f.get(C.part(x), cap+1)+h.get(C.part(y), cap+1))
    return best if best <= cap else None


def frontier_oracle(E):
    """Independent full transcript enumeration for 0-2 questions is below.

    This recurrence uses all labeled first splits on a fixed set. Applied
    for 3-4 questions only to test the frontier costs.
    """
    old = {b: 0 for b in E if sum(b) <= 1}
    yield old
    for k in range(1, 5):
        new = {}
        widths = sorted([sum(comb(k, j) for j in range(k+1) if i < (1 << j))
                         for i in range(1 << k)], reverse=True)
        for b in E:
            if len(b) <= len(widths) and all(x <= y for x, y in zip(b, widths)):
                new[b] = 0
                continue
            for values in product(*[[(v-z, z, 0) for z in range(v+1)] +
                                    [(0, z, v-z) for z in range(v)] for v in b]):
                keys = list(map(C.part, zip(*values)))
                if all(t in old for t in keys):
                    new[b] = min(new.get(b, 1000), max(1, sum(old[t] for t in keys)))
        old = new
        yield old


def exact_words(k, a):
    """No tree recurrence. Try every compatible set of unused words."""
    W = set("".join(w) for w in product("012", repeat=k))

    def ok(x, y):
        i, j = next((p, q) for p, q in zip(x, y) if p != q)
        return i == "1" or j == "1"

    def visit(p, available):
        if not p:
            return True
        if len(available) < sum(p):
            return False
        return any(all(ok(x, y) for x, y in combinations(group, 2))
                   and visit(p[1:], available.difference(group))
                   for group in combinations(available, p[0]))
    return visit(a, W)


def run():
    assert C.verify_table(0, [], C.solve(0, [])) == ([], [])
    assert C.verify_table(0, [0, 0], C.solve(0, [0, 0])) == ([], [0, 0])
    assert C.solve(0, [1, 1]) is None
    assert C.solve(10**20, [0, 3, 2, 0]) == {"": [(1, 1), (2, 2)]}
    print("empty, padded, zero and large budgets pass")
    rng = Random(8501)
    checks = 0
    for a in ((6, 4, 1, 1), (4, 3, 3), (2, 2, 2, 2, 1)):
        D = C.Domain(a)
        for private, cap in product((False, True), (0, 1, 4)):
            f, h = [{b: rng.randrange(4) for b in D.states if rng.randrange(3)}
                    for _ in range(2)]
            got = D.convolution(f, h, private, cap)
            for b in D.states:
                assert got.get(b) == direct(b, f, h, private, cap)
                checks += 1
    print("convolution comparisons", checks)
    for k, a in ((1, [2, 2]), (2, [3, 2, 1]), (0, [])):
        solver = C.Solver(k, a)
        assert solver.trace()["accepted"] == exact_words(k, tuple(a))
        assert solver.trace()["accepted"] == (solver.certificate() is not None)
    sols = C.Solver(4, [5, 3, 2, 2])
    word_tests = certs = 0
    for k, layer in enumerate(frontier_oracle(sols.domain.states)):
        assert sols.tables[k] == layer
        for b in sols.domain.states:
            if k <= 2:
                assert exact_words(k, b) == (b in layer)
                word_tests += 1
            if b in layer:
                a = [*reversed(b), 0]
                T = sols.certificate(k, a)
                marks, load = C.verify_table(k, a, T)
                assert len(marks) <= layer[b]
                rows = C.expand(k, a, T)
                assert C.check_words(k, a, rows) == sum(a)
                for i, ws in enumerate(rows):
                    for j, w in enumerate(ws):
                        for t in range(len(w)):
                            centers, leaves = C.query(rows, w[:t])
                            assert (i in centers)+((i, j) in leaves) == int(w[t])
                certs += 1
    print("labeled cut comparisons", 5*len(sols.domain.states),
          "direct word tests", word_tests, "verified sparse certificates", certs)
    for k in (1, 2, 3):
        a = [1]*(3**k)
        s = C.Solver(k, a)
        t = s.certificate()
        marks, load = C.verify_table(k, a, t)
        assert len(marks) == s.tables[k][tuple(a)] == 3**(k-1)
        assert C.check_words(k, a, C.expand(k, a, t)) == sum(a)
        print("multiple frontier marks", k, len(marks))
    # Reject false positives with excessive reuse, incompatible labels, bad trees or slots.
    for bad in ({"": [(0, 1), (1, 1)]}, {"0": [(0, 1)], "1": [(1, 1)], "2": [(0, 1)]},
                {"0": [(0, 1)], "1": [(1, 1)]}, {"": [(0, 0), (1, 2)]},
                {"": [(0, 1)]}, {"": [(0, 1), (0, 2)]}):
        try:
            C.verify_table(1, [1, 1], bad)
        except ValueError:
            continue
        raise AssertionError("bad certificate accepted")
    print("invalid table checks", 6)
