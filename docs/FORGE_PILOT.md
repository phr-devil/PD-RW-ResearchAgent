# Native Forge DEV comparison — 0.4.0-dev

Reuse original Forge run_integrity, metric_verify, metric_extensions, comparison and statistics; no copied evaluator in this repository. The thin wrapper prechecks project-contained paths, DEV role, declared verified labels, distinct runs and matching protocol, verifies native artifact hashes, recomputes metrics from manifest-bound truth, and compares recomputed rather than rounded reported scores. Classification supports macro_F1 and balanced_accuracy; regression supports group_mean MAE and RMSE. Paired group bootstrap is exploratory, not independent confirmation.

```
python -m research_agent forge-compare --project-root ROOT --forge-root FORGE --baseline B.json --candidate C.json --metric MAE
```

Use an operator-controlled interpreter with the approved Forge core already available. The wrapper is cooperative, not a security sandbox; inputs and trusted native code must remain stable, host must enforce permissions. The original Forge evaluator writes DATA_ACCESS.jsonl and its lock. Authorize those writes as well as DEV reads. No training or official confirmation is authorized by the wrapper. External absolute dataset paths, pooled regression, event metrics and SEALED Runs are intentionally unsupported by this adapter. Original project records remain authoritative.

## Actual local verification

40/40 full tests passed with local reconstructed upstream source subsets on PYTHONPATH (PD-RW-Agent and Forge) and existing scientific Python libraries. Seventeen new Forge tests (12 classification/CLI, 5 regression) include real sklearn dummy/logistic and dummy/linear regression fits on synthetic grouped data. Classification fixture: 16 groups, 4 DEV evaluation groups, macro_F1 1/3 vs 1; regression fixture: 8 groups with unequal sizes, 4 evaluation groups, independently computed group-mean MAE/RMSE. These intentionally simple fixtures test arithmetic, not algorithm novelty.

Rejects score tampering, modified raw artifact, false truth, wrong fold, protocol mismatch, protected paths, SEALED split, external dataset path, unverified declared labels, overlapping train/dev groups and wrong metric family. Native comparison uses recomputed values despite permitted reporting rounding.

No live user workstation/MCP, external specialist provider, real research project or publication result was tested. Direct clone previously unavailable; source subsets are not full installed upstream packages. The operator must verify actual versions and source bytes before production use. No private source data or upstream code is committed here.
