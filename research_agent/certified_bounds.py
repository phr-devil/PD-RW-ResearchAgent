"""Exact conditional task bounds for upper clipping and post-clip bounded error."""
from fractions import Fraction
from .math_probe import _vector
from .certified_lp import solve_certified, verify_optimum, _dot


def _reduce(matrix, task, observed, ceiling, lower, upper, error):
    c, y, s, lo, hi, eps = map(_vector, (task, observed, ceiling, lower, upper, error))
    if not isinstance(matrix, (list, tuple)) or not matrix:
        raise ValueError("nonempty matrix required")
    A = [_vector(row) for row in matrix]
    n = len(c)
    if not (len(A) == len(y) == len(s) == len(eps) and len(lo) == len(hi) == n):
        raise ValueError("inconsistent dimensions")
    if any(len(row) != n for row in A) or any(a > b for a, b in zip(lo, hi)) or any(e < 0 for e in eps):
        raise ValueError("invalid matrix, box or error")
    # z=x-lo >=0; each observation constrains min(A*x,s) to [y-eps,y+eps].
    rows, rhs = [], []
    for i in range(n):
        rows.append([int(i == j) for j in range(n)])
        rhs.append(hi[i] - lo[i])
    for row, obs, cap, e in zip(A, y, s, eps):
        a, b = obs - e, obs + e
        if a > cap:
            return None
        shift = _dot(row, lo)
        rows.append([-v for v in row]); rhs.append(shift - a)
        if b < cap:
            rows.append(row); rhs.append(b - shift)
    return [list(map(str, r)) for r in rows], list(map(str, rhs)), c, lo


def certified_clipped_bounds(matrix, task, observed, ceiling, lower, upper, error, *, max_denominator=1000000):
    """Certify extrema of c^T*x for y=min(A*x,s)+e, |e_i|<=error_i.

    Rational inputs only; finite box; exact A and s; independently bounded
    post-clipping errors. No pre-clipping error, physical or statistical claim.
    Certificates refer to the explicitly returned shifted LP.
    """
    reduced = _reduce(matrix, task, observed, ceiling, lower, upper, error)
    if reduced is None:
        return {"status": "INCONSISTENT_OBSERVATION", "rigorous_certificate": False}
    A, b, c, lo = reduced
    objectives = [list(map(str, c)), list(map(str, [-v for v in c]))]
    results = [solve_certified(A, b, obj, max_denominator) for obj in objectives]
    lp = {"matrix": A, "rhs": b, "objectives": objectives, "shift": list(map(str, lo))}
    if any(r["status"] != "EXACT_OPTIMUM" for r in results):
        return {"status": "NO_EXACT_INTERVAL", "rigorous_certificate": False,
                "lp": lp, "certificates": results}
    # Recheck both endpoints with the existing solver-independent verifier.
    verified = [verify_optimum(A, b, obj, r["primal"], r["dual"]) for obj, r in zip(objectives, results)]
    if any(r["status"] != "EXACT_OPTIMUM" for r in verified):
        raise ValueError("endpoint verification failed")
    offset = _dot(c, lo)
    low = offset + Fraction(verified[0]["optimal_value"])
    high = offset - Fraction(verified[1]["optimal_value"])
    witnesses = [[str(Fraction(v) + shift) for v, shift in zip(r["primal"], lo)] for r in results]
    return {"status": "EXACT_CONDITIONAL_INTERVAL", "rigorous_certificate": True,
            "lower": str(low), "upper": str(high), "identifiable": low == high,
            "minimax_estimate": str((low + high) / 2), "minimax_absolute_error": str((high - low) / 2),
            "lower_witness": witnesses[0], "upper_witness": witnesses[1],
            "lp": lp, "certificates": results}
