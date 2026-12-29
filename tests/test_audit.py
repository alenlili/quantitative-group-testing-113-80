from pathlib import Path
import tempfile
import unittest

from src.audit import agree, area_bound, root_counts, check_pages
from src.certificate import read_cases


class Reconciliation(unittest.TestCase):
    def test_area_gate(self):
        self.assertEqual(area_bound(8), 4480)
        self.assertEqual([sum(i*max(j, c.b-j) <= 4480 for i, j in c.representatives())
                          for c in read_cases()], [1692, 1658])

    def test_same_cardinality_different_state(self):
        c = read_cases()[0]
        root = (60, 45)
        rev = (c.n-60, c.b-45)
        state = (0, 129, 257, 257)
        main = {}, {root: ("stage7", 2, 1)}, {root: {state: 1}}
        directed = {}, {r: ("stage7", 8, 4) for r in [root, rev]}, {
            root: {state: 4}, rev: {(0, 129, 257, 258): 4}}
        with self.assertRaises(ValueError):
            agree(c, main, directed)

    def test_empty_proof_cannot_pass(self):
        c = read_cases()[1]
        with self.assertRaises(ValueError):
            check_pages(c, "PASS K(99,92) > 9")
        with tempfile.TemporaryDirectory() as work:
            prefix = Path(work)/"test"
            prefix.with_suffix(".csv").write_text(
                "takeA,takeB,reason,local_products,stage7_obligations\n", encoding="ascii")
            with self.assertRaises(ValueError):
                root_counts(c, prefix)
