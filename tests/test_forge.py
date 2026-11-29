import csv
import hashlib
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from research_agent.forge import compare_dev_runs


def write_json(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@unittest.skipUnless(importlib.util.find_spec("core") and importlib.util.find_spec("sklearn"),
                     "optional native Forge and sklearn unavailable")
class ForgeTests(unittest.TestCase):
    def setUp(self):
        from sklearn.dummy import DummyClassifier
        from sklearn.linear_model import LogisticRegression
        from sklearn.metrics import f1_score, balanced_accuracy_score
        from sklearn.model_selection import GroupShuffleSplit
        from core.metric_verify import sample_hash

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.forge = Path(importlib.util.find_spec("core").origin).parent.parent
        rows = [(f"S{g}-{j}", f"G{g}", str(j % 2), (-2 if j % 2 == 0 else 2) + g / 100)
                for g in range(16) for j in range(8)]
        with (self.root / "data.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "group", "label", "x"])
            w.writerows(rows)
        X, y, groups = [[r[3]] for r in rows], [r[2] for r in rows], [r[1] for r in rows]
        train, test = next(GroupShuffleSplit(n_splits=1, test_size=0.25, random_state=42).split(X, y, groups))
        self.assertFalse(set(groups[i] for i in train) & set(groups[i] for i in test))
        write_json(self.root / "manifest.json", {"schema_version": "0.1", "datasets": [{
            "dataset_id": "D", "source_url": "https://example.invalid/synthetic", "role": "DEV",
            "group_unit": "group", "label_status": "VERIFIED", "local_path": "data.csv",
            "sha256": sha(self.root / "data.csv"), "group_column": "group",
            "label_column": "label", "sample_id_column": "id"}]})
        for name, model in [("B", DummyClassifier(strategy="most_frequent")), ("C", LogisticRegression())]:
            model.fit([X[i] for i in train], [y[i] for i in train])
            pred = model.predict([X[i] for i in test]).tolist()
            truth = [y[i] for i in test]
            path = self.root / f"{name}-pred.json"
            write_json(path, [{"row_index": int(i), "sample_id": rows[i][0], "group": groups[i],
                               "truth": y[i], "prediction": p} for i, p in zip(test, pred)])
            run = {"schema_version": "0.1", "run_id": name, "task_id": "T", "protocol_id": "P",
                   "dataset_version": sha(self.root / "data.csv"), "code_commit": "synthetic-fixture",
                   "evaluator_version": "fixture-v1", "status": "VALID", "split": "dev",
                   "legal_inputs": ["x"], "group_split": "group-shuffle:group:seed=42:test=0.25",
                   "sample_ids_hash": sample_hash([rows[i][0] for i in test]),
                   "metrics": {"macro_F1": f1_score(truth, pred, average="macro"),
                               "balanced_accuracy": balanced_accuracy_score(truth, pred)},
                   "artifact_refs": [path.name], "artifact_hashes": {path.name: sha(path)},
                   "metric_spec": {"format": "forge-dev-classification-v1", "predictions_ref": path.name,
                                   "manifest_ref": "manifest.json", "manifest_sha256": sha(self.root / "manifest.json"),
                                   "dataset_id": "D"}}
            write_json(self.root / f"{name}.json", run)

    def compare(self):
        return compare_dev_runs(self.root, self.forge, "B.json", "C.json", "macro_F1", iterations=100)

    def change_run(self, **kwargs):
        path = self.root / "C.json"
        data = json.loads(path.read_text())
        data.update(kwargs)
        write_json(path, data)

    def test_real_fits_recomputed(self):
        result = self.compare()
        self.assertAlmostEqual(result["comparison"]["champion_value"], 1 / 3)
        self.assertAlmostEqual(result["comparison"]["challenger_value"], 1)
        self.assertEqual(result["uncertainty"]["n_groups"], 4)
        self.assertFalse(result["scientific_claim_confirmed"])
        self.assertFalse(result["execution_authorized"])
        self.assertEqual(len((self.root / "DATA_ACCESS.jsonl").read_text().splitlines()), 2)

    def test_wrong_score_rejected(self):
        self.change_run(metrics={"macro_F1": 0.99})
        with self.assertRaisesRegex(ValueError, "RECOMPUTED_METRIC_MISMATCH"):
            self.compare()

    def test_tamper_rejected(self):
        (self.root / "C-pred.json").write_text("[]")
        with self.assertRaisesRegex(ValueError, "artifact hash mismatch"):
            self.compare()

    def test_fake_truth_even_with_new_hash(self):
        path = self.root / "C-pred.json"
        rows = json.loads(path.read_text())
        rows[0]["truth"] = "bad"
        write_json(path, rows)
        self.change_run(artifact_hashes={path.name: sha(path)})
        with self.assertRaisesRegex(ValueError, "truth/group disagrees"):
            self.compare()

    def test_wrong_protocol_rejected(self):
        self.change_run(protocol_id="other")
        with self.assertRaisesRegex(ValueError, "NOT_COMPARABLE"):
            self.compare()
        self.assertFalse((self.root / "DATA_ACCESS.jsonl").exists())

    def test_sealed_rejected(self):
        self.change_run(split="sealed")
        with self.assertRaisesRegex(ValueError, "VALID DEV"):
            self.compare()
        self.assertFalse((self.root / "DATA_ACCESS.jsonl").exists())

    def test_wrong_native_path(self):
        with self.assertRaises((ValueError, FileNotFoundError)):
            compare_dev_runs(self.root, self.root, "B.json", "C.json", "macro_F1")

    def test_external_dataset_rejected(self):
        path = self.root / "manifest.json"
        m = json.loads(path.read_text())
        m["datasets"][0]["local_path"] = str(self.root / "data.csv")
        write_json(path, m)
        with self.assertRaisesRegex(ValueError, "project-relative"):
            self.compare()

    def test_rounded_report_not_used_for_comparison(self):
        self.change_run(metrics={"macro_F1": 0.9999995})
        self.assertEqual(self.compare()["comparison"]["challenger_value"], 1.0)

    def test_wrong_fold_rejected(self):
        path = self.root / "C-pred.json"
        rows = json.loads(path.read_text())
        rows.pop()
        write_json(path, rows)
        self.change_run(artifact_hashes={path.name: sha(path)})
        with self.assertRaisesRegex(ValueError, "PREDICTIONS_NOT_ON_FROZEN_DEV_SPLIT"):
            self.compare()

    def test_protected_artifact_rejected(self):
        path = self.root / "SEALED-pred.json"
        path.write_text("[]")
        self.change_run(artifact_refs=[path.name], artifact_hashes={path.name: sha(path)})
        with self.assertRaisesRegex(ValueError, "protected or traversal"):
            self.compare()

    def test_cli_native_comparison(self):
        import subprocess
        import sys
        completed = subprocess.run([sys.executable, "-m", "research_agent", "forge-compare",
                                    "--project-root", str(self.root), "--forge-root", str(self.forge),
                                    "--baseline", "B.json", "--candidate", "C.json",
                                    "--metric", "macro_F1", "--iterations", "100"],
                                   capture_output=True, text=True, check=True)
        self.assertEqual(json.loads(completed.stdout)["status"], "DEV_COMPARISON_RECOMPUTED")
