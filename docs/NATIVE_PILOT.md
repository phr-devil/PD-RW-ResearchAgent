# Native reuse and exact computation pilot — 0.3.0-dev

## Exact LP certificate

For the rational problem min c^T x subject to Ax <= b and x >= 0, a dual vector y <= 0 with A^T y <= c gives a lower bound b^T y. An exactly feasible x and y with c^T x = b^T y certify global optimality by weak duality. SciPy/HiGHS proposes candidates; Fraction arithmetic checks them independently. Approximate reconstruction failure is not a mathematical impossibility or proof of nonoptimality. Only EXACT_OPTIMUM carries an exact optimal value. NO_CERTIFICATE and CERTIFICATE_REJECTED carry none. Infeasibility/unboundedness certificates, nonlinear problems, scalability and empirical conclusions are outside scope.

```python
from research_agent.certified_lp import solve_certified, verify_optimum

r = solve_certified([[2, 1], [1, 2]], [4, 4], [-1, -1])
# EXACT_OPTIMUM, optimal_value="-8/3", primal=["4/3","4/3"], dual=["-1/3","-1/3"]
# Independent verifier uses only the standard library:
v = verify_optimum([[2, 1], [1, 2]], [4, 4], [-1, -1], r["primal"], r["dual"])
```

This is a reusable established mathematical method, not a new theorem or new scientific discovery. Keep original scientific assumptions and evidence separate from solver correctness.

## Native legacy context fallback

If permitted MCP compact resume is unavailable, an already installed/version-checked PD-RW-Agent may be called directly:

```python
from research_agent.legacy import read_context
result = read_context(project_id, approved_root, project_map, workflow_root)
```

All four inputs must be operator-provided within a host-authorized read scope. The trusted host must keep mapping and source paths stable during the call and enforce filesystem permissions. This fallback calls Settings.load, Settings.project and the original get_project_context, rejects root or declared identity conflicts, does not recover full run history, authenticate authors or permit execution. Never upload returned private context to a public repository. Prefer MCP once when available, then this bounded fallback only if needed.

## Actual verification

- 8 new exact-certificate tests and 1 native context test, plus 6 existing math probe tests: 15 passed in local execution.
- 40 randomized box LPs checked against analytic rational optima; 30 randomized coupled 2D LPs checked against independently enumerated exact feasible vertices. Also checked known coupled optimum, false certificates, limited rational reconstruction, infeasible and unbounded solver cases.
- Native context test used original upstream files reconstructed outside this repo with matching Git blob SHA-1: __init__.py e2e6c3c3fd9940441bbb00402d03304e61a81f83; schemas.py e9c8c7264262f2dfeadae12e5b425fa9de0eeab2; config.py 45da0ee70080fb9cd26f6fac416818023aa1c01f; projects.py bd87dc08b15c0b1f1cf5c9d6f4215a59fc06d109. No upstream code vendored. Read of synthetic STATE and rejection of wrong root and identity conflict exercised actual native reader.
- GitHub DNS prevented direct clone; this was a source-subset pilot, not a full installed legacy package or MCP test. Initial declaration audit tests were not rerun in this increment. Full repo test run and host/Forge/Experience/external specialist live pilots remain pending.
- No paid model calls, private artifacts, or external agent execution. Scientific novelty, agent research utility, publication potential and real-world reliability remain NOT_MEASURED.

Run the new tests in an approved environment from repository root with optional SciPy and PD-RW-Agent available:
`python -m unittest discover -s tests -v`
Optional dependency absence skips the corresponding tests; skipped is not passed.
