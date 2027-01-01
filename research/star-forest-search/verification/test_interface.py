"""Public API contracts, including objects that cannot safely be read twice."""
from math import comb
import json
import subprocess
import sys
import criteria as C
import critical as K


def reject(f, *args, kind=TypeError):
    try:
        f(*args)
    except kind:
        return
    raise AssertionError(f"missing {kind.__name__} from {f.__name__}")


def check_bounds_cli():
    def call(a):
        args = [sys.executable, "-I", "-B", "-S", C.__file__, "--bounds", *map(str, a)]
        return subprocess.check_output(args, text=True)

    assert call([3, 2, 2, 1]) == '{"lower": 10, "upper": 35}\n'
    x = comb(10**9 + 800, 800)
    assert x.bit_length() == 17351
    # The isolated child uses its default limit. Older versions may have none.
    limit = getattr(sys.int_info, "default_max_str_digits", 0)
    for a, lo in (([10**9]*800, x), ([10**9] + [1]*799, 10**9 + 1)):
        assert C.shape_bounds(a) == (lo, x)
        obj = json.loads(call(a))
        if limit and x >= 10**limit:
            assert obj["format"] == "hex"
            for key, value in (("lower", lo), ("upper", x)):
                assert obj[key].startswith("0x") and int(obj[key], 16) == value
                assert obj[key + "_bits"] == value.bit_length()
        else:
            assert obj == {"lower": lo, "upper": x}


def run():
    s = C.Solver(0, [2])
    for fn, before, after in (
            (C.solve, (0,), ()), (C.Solver, (0,), ()),
            (s.certificate, (0,), ()), (C.Domain, (), ()),
            (C.verify_table, (0,), ({"": []},)),
            (C.expand, (0,), ({"": []},)), (C.violation, (0,), ()),
            (C.check_words, (0,), ([],)), (C.shape_bounds, (), ()),
            (K.fast, (10,), ()), (K.decide, (10,), ()),
            (K.prepare, (10,), ()), (K.boundary_table, (10,), ())):
        stream = iter((2,))
        reject(fn, *before, stream, *after)
        assert next(stream) == 2
    assert C.solve(0, [2]) is C.solve(0, (2,)) is None
    reject(C.expand, 0, [1], {"": iter([(0, 1)])})
    reject(C.expand, 0, [1], {"": [iter((0, 1))]})
    reject(C.query, [iter(("0",))], "")
    for x in (-1, True, 1.5):
        reject(C.solve, 0, [x], kind=ValueError)
        reject(C.solve, x, [1], kind=ValueError)
    b = (0, 3, 0, 2, 2, 1, 0)
    table = C.solve(2, b)
    assert C.check_words(2, b, C.expand(2, b, table)) == 8
    assert all(b[i] for items in table.values() for i, _ in items)
    a = tuple(K.example(10))
    assert K.fast(10, a) == K.fast(10, list(a))
    reject(K.fast, 10, a+(0,), kind=ValueError)
    for p in ((), (0,), b, (4, 4, 4), (6, 3, 2, 1, 1)):
        lo, hi = C.shape_bounds(p)
        assert lo <= len(C.Domain(p).states) <= hi
    # Rectangular domains have an exact formula. Do not instantiate this domain.
    assert C.shape_bounds([576]*65) == (comb(641, 65),)*2
    check_bounds_cli()
    print("input checks, zero labels and shape bounds pass")
