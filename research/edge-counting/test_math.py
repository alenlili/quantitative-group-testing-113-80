"""Regression and adversarial cases, all local."""
from collections import Counter
from itertools import product
import unittest

import packing
from audit import split, legal, radius, exact_units
from finite import exact, transfer_values, differences, normalize, prefix, f3_scope


class ResearchTests(unittest.TestCase):
    def test_delayed_extremes(self):
        for h in [1,3,12,30]:
            b = radius(h)
            c = 3**(h+49)
            x = 3*b//2
            y = 6*b//5
            for a in [b,2]:
                remaining = c - 36*b*x - 54*b*y - 6*b
                f = Counter({(x,1,1):36*b,(y,1,2):54*b,
                             (a,1,0):remaining//a,(1,1,0):6*b+remaining%a})
                legal(f,h)
                for kid in split(f,packing.shrink(f,h)):
                    legal(kid,h-1)

    def test_midpoint_explicit_cuts(self):
        for parts in [[(8,1,4,0),(5,1,2,0),(5,1,3,1),(5,1,4,1)],
                      [(8,1,4,0),(5,1,2,0),(3,2,2,1),(3,2,3,2)]]:
            replies = [[],[],[]]
            for x,y,i,j in parts:
                replies[0].append((x-i,y-j))
                replies[1].extend([(x-i,j),(i,y-j)])
                replies[2].append((i,j))
            for f in replies:
                self.assertLessEqual(sum(x*y for x,y in f),9)
                self.assertTrue(exact(normalize(f),2))

    def test_pivot(self):
        for x,y in [(1,1),(4,3),(8,8),(37,1)]:
            for t in range(x+1):
                cuts = [(t,1),(x-t,0),(x,y-1)]
                self.assertEqual(sum(i*j for i,j in cuts),x*y-x+t)
                self.assertEqual(sum((x-i)*(y-j) for i,j in cuts),x*y-x+t)

    def test_corruption(self):
        f = packing.pad({(8,7):3**50//56},50)
        plan = packing.balance(f,1536)
        for g in split(f,plan):
            legal(g,0)
        plan[next(iter(plan))] += 1
        with self.assertRaises(ValueError):
            split(f,plan)

    def test_guard(self):
        with self.assertRaises(ValueError):
            packing.pad({(2,2):7},3)
        with self.assertRaises(ValueError):
            packing.start({(257,1):1},50)
        with self.assertRaises(ArithmeticError):
            list(packing.slots(Counter({(3,3,0):1}),2))

    def test_star_and_square(self):
        self.assertTrue(exact(((2,2),),2))
        self.assertFalse(exact(((2,2),(2,2)),2))
        self.assertFalse(exact(((3,1),)*3,2))
        self.assertTrue(exact(((2,1),)*4,2))
        self.assertTrue(exact(normalize([(1,1)]*20+[(2,2)]),2))

    def test_rounded_schedules(self):
        for h in [1,2,7,22,51]:
            b = radius(h)
            c = 3**(h+49)
            for u in [6*b,c//2-1,c//2,c//2+1,c-b-1,c-2,c]:
                with self.subTest(h=h,units=u):
                    f = exact_units(h,u)
                    self.assertEqual(f[packing.UNIT],u)
                    plan = packing.shrink(f,h)
                    reserved = sum(n for cut,n in plan.items() if cut[-1]==1)
                    self.assertEqual(reserved,18*radius(h-1) if u<=c//2 else 0)
                    for g in split(f,plan):
                        legal(g,h-1)

    def test_f3_requires_complete_bipartite_input(self):
        example = f3_scope()
        self.assertEqual(example["answers"],[0,1])
        self.assertEqual((example["mixed_edges"],example["pooled_product"]),(1,2))
        self.assertEqual((example["lhs"],example["rhs"]),(6,5))

    def test_fixed_prefix(self):
        for a,b in product([64,81,112,128],repeat=2):
            p = prefix(max(a,b),min(a,b))
            self.assertGreaterEqual(p["all_mixed"],p["surjective_min"])
            self.assertGreaterEqual(p["all_mixed"],2*(a+b-128))
            self.assertEqual(p["ok"]+p["overload"]+p["other_failures"],729)

    def test_polynomial(self):
        for m in range(3,80):
            d = (m-1).bit_length()-1
            self.assertEqual(differences(m,2*m)[d],1)
            x,y = transfer_values(m,2*m)
            self.assertEqual(differences(m,2*m)[0],x-y)


if __name__ == "__main__":
    unittest.main()
