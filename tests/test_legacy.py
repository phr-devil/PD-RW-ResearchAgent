import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from research_agent.legacy import read_context


@unittest.skipUnless(importlib.util.find_spec("pdrw_agent"), "optional native PD-RW-Agent unavailable")
class NativeContextTests(unittest.TestCase):
    def test_native_context_and_wrong_root(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            project, rules, other = [root / name for name in ("project", "rules", "other")]
            for p in (project, rules, other):
                p.mkdir()
            (rules / "AGENTS.md").write_text("# Synthetic policy\n", encoding="utf-8")
            (rules / "WORKFLOW.md").write_text("# Synthetic workflow\n", encoding="utf-8")
            (project / "STATE.md").write_text("PROJECT_ID: fixture\nACTIVE_TASK: math\n", encoding="utf-8")
            (project / "RESEARCH_RECORD.md").write_text("## 0. Snapshot\nSynthetic only.\n", encoding="utf-8")
            mapping = root / "map.json"
            mapping.write_text(json.dumps({"schema_version": 1, "projects": {"fixture": {"root": str(project), "expected_state_project_id": "fixture"}}}), encoding="utf-8")
            result = read_context("fixture", project, mapping, rules)
            self.assertEqual(result["context"]["state_index"]["ACTIVE_TASK"], "math")
            self.assertFalse(result["execution_authorized"])
            self.assertFalse(result["authorization_verified"])
            with self.assertRaises(ValueError):
                read_context("fixture", other, mapping, rules)
            (project / "STATE.md").write_text("PROJECT_ID: other\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "identity conflict"):
                read_context("fixture", project, mapping, rules)
