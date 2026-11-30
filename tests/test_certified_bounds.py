import importlib.util
import unittest
from fractions import Fraction
from research_agent.certified_bounds import certified_clipped_bounds
from research_agent.certified_lp import verify_optimum


@unittest.skipUnless(importlib.util.find_spec("scipy"), "optional SciPy unavailable")
class BoundsTests(unittest.TestCase):
    def test_original_noiseless_fixture(self):
        r = certified_clipped_bounds([[1, 1, 0], [0, 1, 1]], [1, 0, -1], [2, 3], [3, 3], [0]*3, [3]*3, [0, 0])
        self.assertEqual((r["lower"], r["upper"], r["minimax_absolute_error"]), ("-3", "-1", "1"))
        for obj, cert in zip(r["lp"]["objectives"], r["certificates"]):
            self.assertEqual(verify_optimum(r["lp"]["matrix"], r["lp"]["rhs"], obj, cert["primal"], cert["dual"])["status"], "EXACT_OPTIMUM")

    def test_saturation_boundary_and_shift(self):
        for y, eps, expected in [(1, 0, ("1/2", "1/2")), (1, 1, ("0", "3")), (2, 0, ("1", "3")), (3, 1, ("1", "3")), (-2, 1, ("-3/2", "-1/2"))]:
            r = certified_clipped_bounds([[2]], [1], [y], [2], [-2], [3], [eps])
            self.assertEqual((r["lower"], r["upper"]), expected)
            for x in (r["lower_witness"], r["upper_witness"]):
                self.assertLessEqual(abs(min(2*Fraction(x[0]), 2)-y), eps)

    def test_coupled_noisy_exact(self):
        # Sum of two nonnegative states in [1,2]; difference reaches +/-2.
        r = certified_clipped_bounds([[1, 1]], [1, -1], ["3/2"], [3], [0, 0], [3, 3], ["1/2"])
        self.assertEqual((r["lower"], r["upper"], r["minimax_absolute_error"]), ("-2", "2", "2"))

    def test_inconsistent_or_uncertified_never_gets_interval(self):
        cases = [([[1]], [1], [4], [2], [0], [5], [1], 100),
                 ([[1]], [1], [1], [2], [0], [0], [0], 100),
                 ([[3]], [1], [1], [2], [0], [5], [0], 2)]
        for *args, limit in cases:
            r = certified_clipped_bounds(*args, max_denominator=limit)
            self.assertFalse(r["rigorous_certificate"])
            self.assertNotIn("lower", r)

    def test_bad_inputs(self):
        for err in ([-1], [0.1], [0, 1]):
            with self.assertRaises(ValueError):
                certified_clipped_bounds([[1]], [1], [1], [2], [0], [5], err)
