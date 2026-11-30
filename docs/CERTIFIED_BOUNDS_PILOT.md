# Certified conditional task interval pilot — 0.5.0-dev

## Mathematical scope
For rational A, c, s, finite box l <= x <= u, and y = min(A*x,s) + e with componentwise independently bounded post-clip error |e_i| <= eps_i, the feasible set is a closed bounded polytope (or empty). Each row requires y_i-eps_i <= s_i and A_i*x >= y_i-eps_i. Add A_i*x <= y_i+eps_i only if y_i+eps_i < s_i. Substitute z=x-l >=0 and z<=u-l. Solve min c^T*z and min -c^T*z using the existing certified_lp. Restore c^T*l to both endpoints. Exact primal/dual feasibility and matching objective values prove each attained endpoint. When both certify, the midpoint minimizes worst-case absolute scalar error over the feasible states; its radius is half the interval width. This is conditional mathematics, not a probabilistic confidence interval or a physical validation.

## Actual tests
Five new test methods executed, five passed, zero skipped, zero failed. Python 3.13.5, SciPy 1.17.0, SymPy 1.14.0, NumPy 2.3.5. The two reused source files were matched to base Git blob hashes b3ca25fa8efbfa3d16e35142a9525162600a49dc and dc0abaa3444738f54fd226b2ebda57997ddc480f. Original fixture bounds [-3,-1]; radius 1. One-dimensional analytic cases include negative lower bound, saturation, error interval touching cap, and an observed value above cap within error. Coupled case bounds [-2,2]. Rejected insufficient rational reconstruction and infeasible data. No full upstream regression in this increment.
 
Reproduce: python -m unittest discover -s tests -p test_certified_bounds.py -v

This is a generic reusable mathematical capability, not a newly established scientific contribution. Set-membership estimation via LP is established literature (e.g. https://doi.org/10.1002/acs.2701). Actual host-native public literature search located the publisher record and ToolUniverse SDK documentation, but ToolUniverse itself was not invoked. No real project data, external model, or independent scientific evaluation was accessed. Direct network DNS and missing native dependencies blocked live PD-RW-Agent/Forge/ToolUniverse; ShinkaEvolve remains untested.
