"""Exact verification of candidate LP optima from a numerical solver.

Scope: min c^T x, A x <= b, x >= 0, rational coefficients.
No certificate of infeasibility or unboundedness is implemented.
"""
from fractions import Fraction
from .math_probe import _vector


def _problem(matrix, rhs, objective):
    b, c = _vector(rhs), _vector(objective)
    if not isinstance(matrix, (list, tuple)) or len(matrix) != len(b):
        raise ValueError("matrix and rhs dimensions disagree")
    A = [_vector(row) for row in matrix]
    if any(len(row) != len(c) for row in A):
        raise ValueError("matrix and objective dimensions disagree")
    return A, b, c


def _dot(a, b):
    return sum((x * y for x, y in zip(a, b)), Fraction(0))


def verify_optimum(matrix, rhs, objective, primal, dual):
    """Solver-independent, exact primal/dual certificate verification."""
    A, b, c = _problem(matrix, rhs, objective)
    x, y = _vector(primal), _vector(dual)
    if len(x) != len(c) or len(y) != len(b):
        raise ValueError("certificate dimensions disagree")
    primal_ok = all(v >= 0 for v in x) and all(_dot(row, x) <= v for row, v in zip(A, b))
    dual_ok = all(v <= 0 for v in y) and all(
        _dot(col, y) <= v for col, v in zip(zip(*A), c))
    p, d = _dot(c, x), _dot(b, y)
    exact = primal_ok and dual_ok and p == d
    return {"status": "EXACT_OPTIMUM" if exact else "CERTIFICATE_REJECTED",
            "primal_feasible": primal_ok, "dual_feasible": dual_ok,
            "primal_value": str(p), "dual_value": str(d),
            "optimal_value": str(p) if exact else None}


def solve_certified(matrix, rhs, objective, max_denominator=1000000):
    """HiGHS proposes a rational certificate; exact arithmetic decides acceptance."""
    import math
    from scipy.optimize import linprog

    A, b, c = _problem(matrix, rhs, objective)
    if type(max_denominator) is not int or not 1 <= max_denominator <= 10**9:
        raise ValueError("invalid denominator limit")
    result = linprog(list(map(float, c)), A_ub=[list(map(float, row)) for row in A],
                     b_ub=list(map(float, b)), bounds=(0, None), method="highs")
    if not result.success:
        return {"status": "NO_CERTIFICATE", "solver_status": int(result.status),
                "optimal_value": None}
    values = [*result.x, *result.ineqlin.marginals]
    if not all(math.isfinite(float(v)) for v in values):
        return {"status": "NO_CERTIFICATE", "optimal_value": None}
    def rationalize(v):
        return str(Fraction(float(v)).limit_denominator(max_denominator))
    x, y = [list(map(rationalize, v)) for v in (result.x, result.ineqlin.marginals)]
    checked = verify_optimum(matrix, rhs, objective, x, y)
    return {**checked, "primal": x, "dual": y, "solver_status": int(result.status)}
