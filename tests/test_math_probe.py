import importlib.util
import unittest
from research_agent.math_probe import linear_certificate, clipped_bounds


@unittest.skipUnless(importlib.util.find_spec("sympy"), "optional SymPy unavailable")
class ExactTests(unittest.TestCase):
    def test_task_not_full_state(self):
        A = [[1, 1, 0], [0, 1, 1]]
        self.assertEqual(linear_certificate(A, [1, 0, -1])["measurement_weights"], ["1", "-1"])
        result = linear_certificate(A, [1, 0, 0])
        self.assertFalse(result["identifiable"])
        self.assertEqual(result["null_witness"], ["1", "-1", "1"])

    def test_rational_redundant_rows(self):
        result = linear_certificate([["1/2", 0], [1, 0]], [1, 0])
        self.assertTrue(result["identifiable"])

    def test_bad_input(self):
        for A, c in (([[0.5]], [1]), ([[1, 2]], [1]), ([], [1])):
            with self.assertRaises(ValueError):
                linear_certificate(A, c)


@unittest.skipUnless(importlib.util.find_spec("scipy"), "optional SciPy unavailable")
class NumericalTests(unittest.TestCase):
    def test_saturation(self):
        result = clipped_bounds([[1, 1, 0], [0, 1, 1]], [1, 0, -1], [2, 3], [3, 3], [0, 0, 0], [3, 3, 3])
        self.assertAlmostEqual(result["lower"], -3)
        self.assertAlmostEqual(result["upper"], -1)
        self.assertFalse(result["rigorous_certificate"])

    def test_infeasible_not_a_bound(self):
        result = clipped_bounds([[1]], [1], [2], [3], [0], [1])
        self.assertEqual(result["status"], "NO_NUMERICAL_BOUND")

    def test_impossible_observation(self):
        with self.assertRaises(ValueError):
            clipped_bounds([[1]], [1], [4], [3], [0], [5])
