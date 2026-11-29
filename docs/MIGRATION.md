# Migration and scope

Initial review: upstream directory trees plus selected authority/Skill/boundary files inspected, not a full code audit. No upstream repository is modified.

| Source | Reuse plan | Status |
| --- | --- | --- |
| [PD-RW](https://github.com/phr-devil/Problem-Data-Research-Workflow) | AGENTS / WORKFLOW, v1.14 H3/H4/H6 contract, original confirmation and writing policy; read-only routing | Policy interface designed; host integration untested |
| [PD-RW-Agent](https://github.com/phr-devil/PD-RW-Agent) | compact resume MCP, rule routing, provenance/validity checks, existing trusted host authorization and project identity | Selective external reuse only; no copied code |
| [PD-RW-Orchestrator](https://github.com/phr-devil/PD-RW-Orchestrator) | specialist execution/handoff when measurable benefit exists; required effects fail closed without host bridge | Deferred integration |
| [PD-RW-Experience](https://github.com/phr-devil/PD-RW-Experience) | evidence-backed reviewed lessons and as-of cutoff; trust configuration host-owned | Deferred integration |
| [PD-RW-Case-Knowledge](https://github.com/phr-devil/PD-RW-Case-Knowledge) | permitted case lookup, check applicability against original source | Deferred integration |

No blind copy of schemas or routing logic. Reuse native contracts first; if adapter needed, implement minimal interface, verify real source version and host behavior, test failure paths. Do not migrate project records into this public repo; keep paths and private source material local. Preserve historical author choices; no retrospective re-approval unless required by actual strategy change. If legacy tool unavailable, use authorized original artifacts, never fabricate an integration receipt.

Development order: real host pilot with existing project -> fix shared research capability gaps -> migrate only useful interfaces -> compare against baseline and run a held-out new research problem. Avoid redundant frameworks or a second research ledger.

## Forge addition

[Research-Workflow-Forge](https://github.com/phr-devil/Research-Workflow-Forge) inspected at 9f6bb3a5c67d2cc2d8b086a7f7628a61cc45591b; reuse core.cli, core.metric_verify, tools.data_audit, tools.feasibility_probe and specialist Skills in the original checkout. Actual native commands and boundaries are in [tooling](../skills/research-core/references/tooling.md). No duplicate implementation, no live Forge run in this increment. The generic math probes directly use SymPy and SciPy, not copied old code.
