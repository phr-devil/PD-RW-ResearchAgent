import csv
import hashlib
import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path

from research_agent.forge import compare_dev_runs


def dump(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


@unittest.skipUnless(importlib.util.find_spec("core") and importlib.util.find_spec("sklearn"),
                     "optional native Forge and sklearn unavailable")
class RegressionTests(unittest.TestCase):
    def setUp(self):
        from sklearn.dummy import DummyRegressor
        from sklearn.linear_model import LinearRegression
        from core.metric_verify import sample_hash

        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = root = Path(self.tmp.name)
        self.forge = Path(importlib.util.find_spec("core").origin).parent.parent
        rows = [(f"S{g}-{j}", f"G{g}", g + j / 4, 2 * (g + j / 4) - 3)
                for g in range(8) for j in range(g + 2)]
        with (root / "data.csv").open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["id", "group", "x", "target"])
            w.writerows(rows)
        train = [i for i, row in enumerate(rows) if int(row[1][1:]) < 4]
        dev = [i for i, row in enumerate(rows) if int(row[1][1:]) >= 4]
        split = root / "split.json"
        dump(split, {"train_groups": [f"G{i}" for i in range(4)],
                     "dev_groups": [f"G{i}" for i in range(4, 8)]})
        dump(root / "manifest.json", {"schema_version": "0.1", "datasets": [{
            "dataset_id": "D", "source_url": "https://example.invalid/synthetic", "role": "DEV",
            "group_unit": "group", "label_status": "VERIFIED", "local_path": "data.csv",
            "sha256": sha(root / "data.csv"), "group_column": "group",
            "label_column": "target", "sample_id_column": "id"}]})
        self.expected = {}
        for name, model in [("B", DummyRegressor()), ("C", LinearRegression())]:
            model.fit([[rows[i][2]] for i in train], [rows[i][3] for i in train])
            preds = model.predict([[rows[i][2]] for i in dev]).tolist()
            path = root / f"{name}-pred.json"
            dump(path, [{"row_index": i, "prediction": p} for i, p in zip(dev, preds)])
            errors = [[p - rows[i][3] for i, p in zip(dev, preds) if rows[i][1] == f"G{g}"]
                      for g in range(4, 8)]
            metrics = {"MAE": sum(sum(map(abs, e)) / len(e) for e in errors) / 4,
                       "RMSE": sum(math.sqrt(sum(v*v for v in e) / len(e)) for e in errors) / 4}
            self.expected[name] = metrics
            dump(root / f"{name}.json", {"schema_version": "0.1", "run_id": name,
                "task_id": "T", "protocol_id": "P", "dataset_version": sha(root / "data.csv"),
                "code_commit": "synthetic-fixture", "evaluator_version": "fixture-v1",
                "status": "VALID", "split": "dev", "legal_inputs": ["x"],
                "group_split": "pinned-groups:" + sha(split),
                "sample_ids_hash": sample_hash([rows[i][0] for i in dev]), "metrics": metrics,
                "artifact_refs": [path.name], "artifact_hashes": {path.name: sha(path)},
                "metric_spec": {"format": "forge-dev-regression-v1", "predictions_ref": path.name,
                    "manifest_ref": "manifest.json", "manifest_sha256": sha(root / "manifest.json"),
                    "dataset_id": "D", "split_ref": split.name, "split_sha256": sha(split),
                    "aggregation": "group_mean"}})

    def compare(self, metric="MAE"):
        return compare_dev_runs(self.root, self.forge, "B.json", "C.json", metric, iterations=100)

    def modify_spec(self, name, **kwargs):
        path = self.root / f"{name}.json"
        data = json.loads(path.read_text())
        data["metric_spec"].update(kwargs)
        dump(path, data)

    def test_unequal_group_sizes_and_direction(self):
        for metric in ("MAE", "RMSE"):
            result = self.compare(metric)
            comp = result["comparison"]
            self.assertEqual(comp["direction"], "minimize")
            self.assertAlmostEqual(comp["improvement_direction_delta"], self.expected["B"][metric] - self.expected["C"][metric])
            self.assertEqual(result["uncertainty"]["n_groups"], 4)
            self.assertGreater(result["uncertainty"]["directional_delta_ci95"][0], 0)
            self.assertFalse(result["scientific_claim_confirmed"])

    def test_overlap_even_with_updated_hash_rejected(self):
        split = self.root / "split.json"
        data = json.loads(split.read_text())
        data["train_groups"].append("G4")
        dump(split, data)
        for name in ("B", "C"):
            self.modify_spec(name, split_sha256=sha(split))
            p = self.root / f"{name}.json"
            run = json.loads(p.read_text())
            run["group_split"] = "pinned-groups:" + sha(split)
            dump(p, run)
        with self.assertRaisesRegex(ValueError, "independent groups overlap"):
            self.compare()

    def test_pooled_and_protected_split_rejected(self):
        self.modify_spec("C", aggregation="pooled")
        with self.assertRaisesRegex(ValueError, "group_mean"):
            self.compare()
        p = self.root / "SEALED-split.json"
        p.write_text("{}")
        self.modify_spec("C", aggregation="group_mean", split_ref=p.name)
        with self.assertRaisesRegex(ValueError, "protected or traversal"):
            self.compare()

    def test_wrong_metric_family(self):
        with self.assertRaisesRegex(ValueError, "evaluator format"):
            self.compare("macro_F1")

    def test_unverified_labels_rejected(self):
        p = self.root / "manifest.json"
        data = json.loads(p.read_text())
        data["datasets"][0]["label_status"] = "UNKNOWN"
        dump(p, data)
        with self.assertRaisesRegex(ValueError, "VERIFIED DEV labels"):
            self.compare()
