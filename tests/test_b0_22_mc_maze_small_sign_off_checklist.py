from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.mc_maze_small import (
    B0_22_SIGN_OFF_CHECKLIST_RELATIVE_PATH,
    B0_22_SIGN_OFF_RECEIPT_FIELDS,
    validate_b0_22_sign_off_checklist,
)


DESIGN_PATH = (
    REPO_ROOT
    / "protocols"
    / "b0"
    / "development-operational-authorization-workflow-design-v0.1.json"
)
MARKDOWN_PATH = (
    REPO_ROOT
    / "docs"
    / "plans"
    / "b0-22-mc-maze-small-ten-decision-sign-off-checklist.md"
)


class B022McMazeSmallSignOffChecklistTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.path = REPO_ROOT / B0_22_SIGN_OFF_CHECKLIST_RELATIVE_PATH
        cls.value = json.loads(cls.path.read_text(encoding="utf-8"))
        cls.design = json.loads(DESIGN_PATH.read_text(encoding="utf-8"))
        cls.markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    def test_checklist_is_valid_deterministic_and_blocked(self) -> None:
        self.assertEqual([], validate_b0_22_sign_off_checklist(self.value))
        self.assertEqual("DECISION_REQUIRED", self.value["status"])
        self.assertEqual("E0", self.value["evidence_stage"])
        self.assertTrue(self.value["all_authorization_flags_false"])
        self.assertFalse(self.value["dataset_split_consumed"])
        flags = self.value["current_gate"]["authorization_flags"]
        self.assertTrue(flags)
        self.assertTrue(all(flag is False for flag in flags.values()))
        self.assertFalse(self.value["current_gate"]["execution_ready"])
        self.assertFalse(self.value["current_gate"]["retention_ready"])
        self.assertEqual(
            [], self.value["current_gate"]["approved_development_seed_ids"]
        )
        self.assertIn(self.value["content_sha256"], self.markdown)
        self.assertNotIn("/Users/", self.path.read_text(encoding="utf-8"))
        self.assertNotIn("/Users/", self.markdown)

    def test_exactly_ten_named_decisions_match_design_gate(self) -> None:
        decisions = self.value["decisions"]
        self.assertEqual(10, len(decisions))
        self.assertEqual(
            [f"D{index}" for index in range(1, 11)],
            [item["decision_id"] for item in decisions],
        )
        self.assertEqual(
            self.design["current_gate"]["unresolved_decisions"],
            [item["unresolved_decision_id"] for item in decisions],
        )
        for item in decisions:
            with self.subTest(decision=item["decision_id"]):
                for key in (
                    "question",
                    "options_fields",
                    "recommended_default",
                    "blocking_consequence",
                    "recorded_in",
                ):
                    self.assertTrue(item.get(key))
                self.assertIsInstance(item["options_fields"], list)
                self.assertIn(item["decision_id"], self.markdown)
                self.assertIn(item["decision_key"], self.markdown)
                self.assertIn(item["recommended_default"], self.markdown)

    def test_flow_contract_binds_oster_receipt_and_invariantcomputer_bundle(self) -> None:
        flow = self.value["flow_contract"]
        self.assertFalse(flow["schema_changes_required"])
        self.assertEqual("OSTERTomographyReceipt", flow["ofs_record_type"])
        self.assertEqual("OBSERVATION_ARTIFACT", flow["ofs_target_role"])
        self.assertEqual("E1", flow["ofs_claim_rung_ceiling"])
        self.assertEqual("E1", flow["ceiling"])
        self.assertEqual("NO_AUTHORITY", flow["authority_state"])
        self.assertFalse(flow["scientific_claim_ready"])
        self.assertFalse(flow["raw_neural_payload_embedded"])
        bundle = flow["invariantcomputer_bundle"]
        self.assertEqual("neural-atlas-bundle.v1", bundle["schema_version"])
        self.assertEqual("NO_AUTHORITY", bundle["authority_state"])
        self.assertFalse(bundle["execution_authorized"])
        self.assertFalse(bundle["raw_payloads_included"])
        self.assertEqual("E1", bundle["record_type_ceiling"])
        self.assertEqual(
            B0_22_SIGN_OFF_RECEIPT_FIELDS,
            tuple(field["name"] for field in bundle["receipt_fields"]),
        )
        self.assertEqual(
            [
                "receiptId",
                "recordType",
                "sourceRepository",
                "sourceRevision",
                "receiptSha256",
                "evidenceStage",
                "evidenceStageCeiling",
                "gateVerdict",
                "summary",
            ],
            list(B0_22_SIGN_OFF_RECEIPT_FIELDS),
        )
        self.assertIn("OSTERTomographyReceipt", self.markdown)
        self.assertIn("neural-atlas-bundle.v1", self.markdown)
        self.assertIn("NO_AUTHORITY", self.markdown)

    def test_digest_and_blocking_mutations_fail_closed(self) -> None:
        tampered = deepcopy(self.value)
        tampered["decisions"][0]["recommended_default"] = "Use a service account."
        errors = validate_b0_22_sign_off_checklist(tampered)
        self.assertTrue(any("B0_22_CHECKLIST_DIGEST" in error for error in errors))

        # Recompute the digest for the remaining mutations so digest is not the only failure.
        import hashlib

        def with_digest(payload: dict) -> dict:
            payload = deepcopy(payload)
            payload.pop("content_sha256", None)
            payload["content_sha256"] = hashlib.sha256(
                json.dumps(payload, sort_keys=True, separators=(",", ":")).encode(
                    "utf-8"
                )
            ).hexdigest()
            return payload

        unauthorized = deepcopy(self.value)
        unauthorized["current_gate"]["authorization_flags"]["execution_authorized"] = True
        errors = validate_b0_22_sign_off_checklist(with_digest(unauthorized))
        self.assertTrue(any("B0_22_CHECKLIST_AUTH" in error for error in errors))

        consumed = deepcopy(self.value)
        consumed["dataset_split_consumed"] = True
        errors = validate_b0_22_sign_off_checklist(with_digest(consumed))
        self.assertTrue(any("B0_22_CHECKLIST_SPLIT" in error for error in errors))

        missing_decision = deepcopy(self.value)
        missing_decision["decisions"] = missing_decision["decisions"][:9]
        errors = validate_b0_22_sign_off_checklist(with_digest(missing_decision))
        self.assertTrue(any("exactly ten decisions" in error for error in errors))

        bad_flow = deepcopy(self.value)
        bad_flow["flow_contract"]["ofs_claim_rung_ceiling"] = "E2"
        errors = validate_b0_22_sign_off_checklist(with_digest(bad_flow))
        self.assertTrue(any("ceiling must be E1" in error for error in errors))

        bad_fields = deepcopy(self.value)
        bad_fields["flow_contract"]["invariantcomputer_bundle"]["receipt_fields"].pop()
        errors = validate_b0_22_sign_off_checklist(with_digest(bad_fields))
        self.assertTrue(
            any("receipt field roster" in error for error in errors)
        )


if __name__ == "__main__":
    unittest.main()
