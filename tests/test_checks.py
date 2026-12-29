import unittest

from src.certificate import DATA, read_cases, validate_hints, validate_prices
from src.witness import extend, partition, read_masks, simulate


class Inputs(unittest.TestCase):
    def test_route_is_bound_to_the_root(self):
        c, d = read_cases()
        rows = (c.path / "route.txt").read_text().splitlines()
        with self.assertRaises(ValueError):
            validate_hints(rows, d.n)
        with self.assertRaises(ValueError):
            validate_hints(rows[:-1], c.n)

    def test_corrupt_lift(self):
        lines = (DATA / "coeff.txt").read_text().splitlines()
        first = lines.index("4 46") + 1
        for row in ("1 100 1", "2 2 9000000 3 8000000", "1 2 -1", "0"):
            with self.subTest(row=row), self.assertRaises(ValueError):
                validate_prices(lines[:first] + [row] + lines[first+1:])

    def test_tree_parser(self):
        for data in (["- 1 0", "- 1 1"], ["- 2 0"], ["- 0 0", "3 0 0"],
                     ["- 1 1", "01 0 1"]):
            with self.subTest(rows=data), self.assertRaises(ValueError):
                read_masks(data, 1, 1, 3)

    def test_injective_and_complete(self):
        with self.assertRaises(ValueError):
            simulate(2, 1, 1, lambda h: (0, 0))
        with self.assertRaises(ValueError):
            partition(["- 1 0", "0 0 0"], 1, 1, 2)

    def test_identify_extra_item(self):
        # A lone defective in B takes the two possible single-bit replies.
        used, out = simulate(2, 2, 2, extend({"": (0, 1)}, 1, 2, 1))
        self.assertEqual(used[""], (2, 0))
        self.assertEqual(out, {"00": (0, 1), "01": (0, 0), "10": (1, 0), "11": (1, 1)})
