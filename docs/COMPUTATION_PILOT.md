# Public computation integration pilot

This is a synthetic linear/clipped inverse problem illustrating tool use, not a new scientific finding or project58 result.

With A=[[1,1,0],[0,1,1]], the task c=[1,0,-1] is recoverable from exact unclipped observations by weights [1,-1], although the full state is not identifiable. The null-space witness [1,-1,1] changes x1 with the same measurement. This uses standard row-space/null-space linear algebra, not a novelty claim.

For upper-clipped y=min(Ax,[3,3]), observed y=[2,3] and x in [0,3]^3, the numerical LP gives task interval [-3,-1]. In this specific synthetic case an independent hand derivation gives the same bounds: x1=2-x2, 0<=x2<=2, x3>=3-x2 and x3<=3. Therefore x1-x3<=-1 and >=-3, attained respectively by (2,0,3) and (0,2,3). The generic floating-point LP is NOT an exact interval certificate.

Run from repository root in an approved environment with SymPy and SciPy available:
```
python -m research_agent.math_probe
python -m unittest discover -s tests -p test_math_probe.py -v
```
Actual local run: Python 3.13.5 / SymPy 1.14.0 / SciPy 1.17.0 / NumPy 2.3.5. Six new tests passed; direct clone unavailable in local environment (DNS). Source blobs must match the locally tested bytes. These tests cover exact weights/witness, rational redundancy, invalid inputs, clipped bounds and infeasible/impossible observations. External specialist tools and scientific productivity have not been measured.
