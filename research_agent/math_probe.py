"""Small scientific probes, not novelty claims or authorization checks."""
from fractions import Fraction
import json
import re


def _rational(value):
    if type(value) is int:
        return Fraction(value)
    if isinstance(value, str) and re.fullmatch(r"[+-]?\d+(?:/\d+)?", value):
        return Fraction(value)
    raise ValueError("use integer or rational-string input; floats are not exact")


def _vector(values):
    if not isinstance(values, (list, tuple)) or not values:
        raise ValueError("nonempty vector required")
    return [_rational(v) for v in values]


def linear_certificate(matrix, task):
    """Exact row-space test for y=A*x and task=c^T*x on unrestricted R^n."""
    import sympy as sp

    c = _vector(task)
    if not isinstance(matrix, (list, tuple)) or not matrix:
        raise ValueError("nonempty matrix required")
    rows = [_vector(row) for row in matrix]
    if any(len(row) != len(c) for row in rows):
        raise ValueError("matrix and task dimensions disagree")
    A, C = sp.Matrix(rows), sp.Matrix(c)
    scope = "exact linear observations; unrestricted real state; no noise or clipping"
    for v in A.nullspace():
        delta = C.dot(v)
        if delta != 0:
            assert A * v == sp.zeros(A.rows, 1)
            return {"identifiable": False, "null_witness": list(map(str, v)),
                    "task_difference": str(delta), "scope": scope}
    weights, params = A.T.gauss_jordan_solve(C)
    weights = weights.subs({p: 0 for p in params})
    assert A.T * weights == C
    return {"identifiable": True, "measurement_weights": list(map(str, weights)),
            "scope": scope}


def clipped_bounds(matrix, task, observed, ceiling, lower, upper):
    """Numerical LP bounds for y=min(A*x, ceiling), with finite box constraints.

    No lower clipping, noise, rounding model or strict interval certificate.
    Inputs are exact rationals; SciPy/HiGHS solves a floating-point relaxation.
    """
    import numpy as np
    from scipy.optimize import linprog

    c, y, s = map(_vector, (task, observed, ceiling))
    lo, hi = map(_vector, (lower, upper))
    if not isinstance(matrix, (list, tuple)) or not matrix:
        raise ValueError("nonempty matrix required")
    A = [_vector(row) for row in matrix]
    if not (len(A) == len(y) == len(s) and len(lo) == len(hi) == len(c)):
        raise ValueError("inconsistent dimensions")
    if any(len(row) != len(c) for row in A) or any(a > b for a, b in zip(lo, hi)):
        raise ValueError("inconsistent matrix or box")
    eq, eb, ub, bb = [], [], [], []
    for row, obs, cap in zip(A, y, s):
        if obs > cap:
            raise ValueError("observation exceeds ceiling")
        if obs == cap:
            ub.append([-v for v in row]); bb.append(-cap)
        else:
            eq.append(row); eb.append(obs)
    def arr(v):
        return np.asarray(v, dtype=float) if v else None
    objective = arr(c)
    kwargs = dict(A_eq=arr(eq), b_eq=arr(eb), A_ub=arr(ub), b_ub=arr(bb),
                  bounds=list(zip(map(float, lo), map(float, hi))), method="highs")
    low, high = [linprog(sign * objective, **kwargs) for sign in (1, -1)]
    if not low.success or not high.success:
        return {"status": "NO_NUMERICAL_BOUND", "solver_status": [int(low.status), int(high.status)],
                "rigorous_certificate": False}
    return {"status": "NUMERICAL_ONLY", "lower": float(low.fun), "upper": float(-high.fun),
            "lower_witness": low.x.tolist(), "upper_witness": high.x.tolist(),
            "rigorous_certificate": False}


def demo():
    import scipy
    import sympy
    A = [[1, 1, 0], [0, 1, 1]]
    c = [1, 0, -1]
    return {"case": "PUBLIC_SYNTHETIC_NOT_NOVELTY", "versions": {"sympy": sympy.__version__, "scipy": scipy.__version__},
            "linear_task": linear_certificate(A, c),
            "linear_state_component": linear_certificate(A, [1, 0, 0]),
            "clipped_task": clipped_bounds(A, c, [2, 3], [3, 3], [0, 0, 0], [3, 3, 3])}


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2, allow_nan=False))
