import importlib.util
import random
from itertools import combinations
import unittest
from fractions import Fraction
from research_agent.certified_lp import verify_optimum, solve_certified


class CertificateTests(unittest.TestCase):
    def test_fractional_optimum(self):
        result = verify_optimum([[3]], [1], [-1], ["1/3"], ["-1/3"])
        self.assertEqual(result["optimal_value"], "-1/3")

    def test_reject_rounded_and_forged(self):
        for x, y in [(["333/1000"], ["-1/3"]), (["1/3"], [0]), (["2/3"], ["-1/3"]), (["1/3"], [1])]:
            self.assertEqual(verify_optimum([[3]], [1], [-1], x, y)["status"], "CERTIFICATE_REJECTED")

    def test_invalid_dimensions(self):
        with self.assertRaises(ValueError):
            verify_optimum([[3]], [1], [-1], [1, 2], [-1])


@unittest.skipUnless(importlib.util.find_spec("scipy"), "optional SciPy unavailable")
class SolverTests(unittest.TestCase):
    def test_random_box_optima(self):
        rng = random.Random(17)
        for _ in range(40):
            n = rng.randint(1, 6)
            weights = [rng.randint(1, 9) for _ in range(n)]
            b = [rng.randint(1, 9) for _ in range(n)]
            c = [rng.randint(-9, 9) for _ in range(n)]
            A = [[weights[i] if i == j else 0 for j in range(n)] for i in range(n)]
            expected = sum(Fraction(min(0, ci) * bi, wi) for ci, bi, wi in zip(c, b, weights))
            result = solve_certified(A, b, c)
            self.assertEqual(result["status"], "EXACT_OPTIMUM")
            self.assertEqual(Fraction(result["optimal_value"]), expected)

    def test_coupled(self):
        result = solve_certified([[2, 1], [1, 2]], [4, 4], [-1, -1])
        self.assertEqual(result["optimal_value"], "-8/3")

    def test_coupled_random_exact_vertices(self):
        rng = random.Random(23)
        for _ in range(30):
            A = [[1, 0], [0, 1]] + [[rng.randint(1, 7), rng.randint(1, 7)] for _ in range(4)]
            b = [rng.randint(1, 9) for _ in A]
            c = [rng.randint(-9, 9), rng.randint(-9, 9)]
            rows = list(zip(A + [[-1, 0], [0, -1]], b + [0, 0]))
            values = []
            for ((a, d), r), ((e, f), s) in combinations(rows, 2):
                det = a * f - d * e
                if not det:
                    continue
                x, y = Fraction(r * f - d * s, det), Fraction(a * s - r * e, det)
                if all(g * x + h * y <= t for (g, h), t in rows):
                    values.append(c[0] * x + c[1] * y)
            result = solve_certified(A, b, c)
            self.assertEqual(result["status"], "EXACT_OPTIMUM")
            self.assertEqual(Fraction(result["optimal_value"]), min(values))

    def test_denominator_limit_rejects(self):
        self.assertEqual(solve_certified([[3]], [1], [-1], 2)["status"], "CERTIFICATE_REJECTED")

    def test_nonoptimal_status(self):
        for A, b, c in [([[1]], [-1], [1]), ([[-1]], [0], [-1])]:
            self.assertEqual(solve_certified(A, b, c)["status"], "NO_CERTIFICATE")
