"""Native Forge DEV evaluation; not an authorization or sandbox boundary."""
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

CLASSIFICATION = "forge-dev-classification-v1"
REGRESSION = "forge-dev-regression-v1"
METRICS = {"macro_F1", "balanced_accuracy", "MAE", "RMSE"}
REGRESSION_METRICS = {"MAE", "RMSE"}


def _local(root, ref, *, exists=True):
    if not isinstance(ref, str) or not ref or Path(ref).is_absolute():
        raise ValueError("expected project-relative path")
    raw = Path(ref)
    path = (root / raw).resolve(strict=exists)
    if path == root or not path.is_relative_to(root):
        raise ValueError("path escapes approved project")
    for part in (*raw.parts, *path.relative_to(root).parts):
        if part == ".." or any(t in part.casefold() for t in ("sealed", "holdout", "confirmation")):
            raise ValueError("protected or traversal path")
    if exists and not path.is_file():
        raise ValueError("expected regular file")
    return path


def _json(path):
    if path.stat().st_size > 2 * 1024 * 1024:
        raise ValueError("oversized declaration")
    raw = path.read_bytes()
    obj = json.loads(raw.decode("utf-8"))
    if not isinstance(obj, dict):
        raise ValueError("expected JSON object")
    return obj, hashlib.sha256(raw).hexdigest()


def _check_native(forge_root):
    core_root = (forge_root / "core").resolve(strict=True)
    spec = importlib.util.find_spec("core")
    if not spec or not spec.origin or Path(spec.origin).resolve() != core_root / "__init__.py":
        raise ValueError("native Forge core not on approved interpreter path")
    for name, module in tuple(sys.modules.items()):
        if name == "core" or name.startswith("core."):
            origin = getattr(module, "__file__", None)
            if not origin or not Path(origin).resolve().is_relative_to(core_root):
                raise ValueError("conflicting native core module")


def _prepare(root, ref, metric):
    run, digest = _json(_local(root, ref))
    if run.get("split") != "dev" or run.get("status") != "VALID":
        raise ValueError("only VALID DEV Runs are supported")
    spec = run.get("metric_spec")
    expected = REGRESSION if metric in REGRESSION_METRICS else CLASSIFICATION
    if not isinstance(spec, dict) or spec.get("format") != expected:
        raise ValueError("metric does not match supported native evaluator format")
    if expected == REGRESSION:
        if spec.get("aggregation") != "group_mean":
            raise ValueError("paired regression requires group_mean aggregation")
        _json(_local(root, spec.get("split_ref")))
    refs = run.get("artifact_refs")
    if not isinstance(refs, list) or not refs or len(refs) > 32:
        raise ValueError("invalid artifact refs")
    for artifact in refs:
        _local(root, artifact)
    if spec.get("predictions_ref") not in refs:
        raise ValueError("predictions must be a Run artifact")
    manifest, _ = _json(_local(root, spec.get("manifest_ref")))
    datasets = manifest.get("datasets")
    if not isinstance(datasets, list) or any(not isinstance(d, dict) for d in datasets):
        raise ValueError("invalid manifest datasets")
    matches = [d for d in datasets if d.get("dataset_id") == spec.get("dataset_id")]
    if len(matches) != 1 or matches[0].get("role") != "DEV":
        raise ValueError("expected exactly one DEV dataset")
    if matches[0].get("label_status") != "VERIFIED":
        raise ValueError("expected declared VERIFIED DEV labels")
    _local(root, matches[0].get("local_path"))
    return run, digest


def compare_dev_runs(project_root, forge_root, baseline_ref, candidate_ref, metric, *, iterations=300):
    """Use native Run integrity, comparison and group bootstrap in that order.

    Operator must authorize project-local DEV reads AND native DATA_ACCESS log
    writes, pin native checkout/interpreter and keep inputs stable. This wrapper
    is cooperative; it is not an OS sandbox or proof of training provenance.
    """
    if metric not in METRICS or type(iterations) is not int or not 100 <= iterations <= 5000:
        raise ValueError("unsupported metric or bootstrap iterations")
    root = Path(project_root).resolve(strict=True)
    forge = Path(forge_root).resolve(strict=True)
    for log in ("DATA_ACCESS.jsonl", ".forge-data-access.lock"):
        path = root / log
        if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
            raise ValueError("native access log must be a regular unaliased file")
    baseline, baseline_sha = _prepare(root, baseline_ref, metric)
    candidate, candidate_sha = _prepare(root, candidate_ref, metric)
    if baseline.get("run_id") == candidate.get("run_id"):
        raise ValueError("distinct Run IDs required")
    _check_native(forge)
    from core.run_integrity import validate_run_evidence
    from core.comparison import compare_runs
    from core.statistics import group_bootstrap

    lower = metric in REGRESSION_METRICS
    compare_runs(baseline, candidate, metric, lower_is_better=lower)  # Reject incompatible declarations before data reads.
    receipts = [validate_run_evidence(root, run) for run in (baseline, candidate)]
    if any(r.get("integrity") != "METRICS_RECOMPUTED" for r in receipts):
        raise ValueError("native metric recomputation unavailable")
    checked = [{**run, "metrics": {key: receipt["metric_receipt"]["computed"][key]
                                   for key in run["metrics"]}}
               for run, receipt in zip((baseline, candidate), receipts)]
    comparison = compare_runs(*checked, metric, lower_is_better=lower)
    uncertainty = group_bootstrap(root, baseline, candidate, metric, lower_is_better=lower, iterations=iterations)
    return {"status": "DEV_COMPARISON_RECOMPUTED", "source": "native Forge",
            "run_sha256": {"baseline": baseline_sha, "candidate": candidate_sha},
            "receipts": receipts, "comparison": comparison, "uncertainty": uncertainty,
            "scientific_claim_confirmed": False, "authorization_verified": False,
            "execution_authorized": False}
