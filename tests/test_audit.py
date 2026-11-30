import copy
import json
import unittest
from pathlib import Path

from research_agent.audit import audit


class AuditTests(unittest.TestCase):
    def setUp(self):
        self.packet = json.loads((Path(__file__).resolve().parents[1] /
                                  "examples/packet.synthetic.json").read_text(encoding="utf-8"))

    def test_candidate_is_not_verified(self):
        result = audit(self.packet)
        self.assertEqual(result["status"], "DECLARATIONS_ONLY_OK")
        self.assertFalse(result["authorization_verified"])
        self.assertFalse(result["scientific_validity_verified"])
        self.assertFalse(result["execution_authorized"])

    def test_missing_reference(self):
        self.packet["claims"][0]["evidence_ids"] = ["missing"]
        self.assertTrue(audit(self.packet)["issues"])

    def test_confirmation_not_run(self):
        self.packet["claims"][0]["state"] = "confirmed"
        self.packet["claims"][0]["confirmation_protocol_ref"] = "synthetic"
        self.assertTrue(audit(self.packet)["issues"])

    def test_simulation_not_empirical_confirmation(self):
        self.packet["claims"][0].update(kind="empirical", state="confirmed",
                                       confirmation_protocol_ref="synthetic")
        self.packet["evidence"][0].update(kind="simulation", state="positive",
                                         independent=True, source_ref="synthetic")
        self.assertTrue(audit(self.packet)["issues"])

    def test_positive_declarations_never_authorize(self):
        self.packet["claims"][0].update(state="confirmed", confirmation_protocol_ref="synthetic")
        self.packet["evidence"][0].update(state="positive", independent=True, source_ref="synthetic")
        result = audit(self.packet)
        self.assertFalse(result["issues"])
        self.assertFalse(result["execution_authorized"])

    def test_conflicting_evidence_requires_resolution(self):
        self.packet["claims"][0].update(state="confirmed", confirmation_protocol_ref="synthetic")
        self.packet["evidence"][0].update(state="positive", independent=True, source_ref="synthetic")
        self.packet["evidence"].append({"id": "E2", "kind": "theory", "state": "negative",
                                        "source_ref": "synthetic"})
        self.packet["claims"][0]["evidence_ids"].append("E2")
        self.assertTrue(audit(self.packet)["issues"])

    def test_malformed_types(self):
        for bad in (None, [], {"evidence": "x"}, {"claims": [None]}):
            self.assertTrue(audit(bad)["issues"])
        for field in ("kind", "state"):
            packet = copy.deepcopy(self.packet)
            packet["claims"][0][field] = {}
            self.assertTrue(audit(packet)["issues"])

    def test_duplicate_id(self):
        self.packet["evidence"].append(copy.deepcopy(self.packet["evidence"][0]))
        self.assertTrue(audit(self.packet)["issues"])


if __name__ == "__main__":
    unittest.main()
