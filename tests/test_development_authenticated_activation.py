from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.authenticated_activation import (
    AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH,
    AUTHENTICATED_DECISION_CONFORMANCE_SCHEMA_RELATIVE_PATH,
    AUTHENTICATED_DECISION_CONFORMANCE_SCHEMA_URI,
    AUTHENTICATED_DECISION_ENVELOPE_SCHEMA_RELATIVE_PATH,
    AUTHENTICATED_DECISION_ENVELOPE_SCHEMA_URI,
    AUTHENTICATED_DECISION_EVENT_SCHEMA_RELATIVE_PATH,
    AUTHENTICATED_DECISION_EVENT_SCHEMA_URI,
    PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET,
    AuthenticatedDecisionAuthorizationError,
    AuthenticatedDecisionConformanceStatus,
    AuthenticatedDecisionLifecycleState,
    build_invented_authenticated_activation_decision_envelope,
    load_development_authenticated_decision_conformance_contract,
    persist_invented_authenticated_activation_decision,
    run_development_authenticated_decision_persistence_conformance,
    transition_persisted_invented_authenticated_decision,
    validate_development_authenticated_decision_conformance_contract,
    validate_invented_authenticated_activation_decision_envelope,
)
from neural_observatory.metrics import canonical_json_sha256
from neural_observatory.protocols import SplitRole, load_b0_records


class DevelopmentAuthenticatedActivationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.value = json.loads(
            (REPO_ROOT / AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
        cls.contract = (
            load_development_authenticated_decision_conformance_contract(REPO_ROOT)
        )
        cls.envelope = build_invented_authenticated_activation_decision_envelope(
            REPO_ROOT
        )

    def test_contract_is_frozen_bound_and_keeps_live_blockers_open(self) -> None:
        report = validate_development_authenticated_decision_conformance_contract(
            self.value,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            (
                "run_bound_preflight_receipt_not_issued",
                "execution_authorization_not_granted",
                "result_retention_not_authorized",
            ),
            self.contract.remaining_blockers,
        )
        self.assertEqual("NONE", self.contract.scientific_claim_authority)
        self.assertIn("INVENTED_", self.contract.execution_authority)

    def test_three_schemas_are_closed_and_have_exact_identity(self) -> None:
        expected = (
            (
                AUTHENTICATED_DECISION_CONFORMANCE_SCHEMA_RELATIVE_PATH,
                AUTHENTICATED_DECISION_CONFORMANCE_SCHEMA_URI,
            ),
            (
                AUTHENTICATED_DECISION_ENVELOPE_SCHEMA_RELATIVE_PATH,
                AUTHENTICATED_DECISION_ENVELOPE_SCHEMA_URI,
            ),
            (
                AUTHENTICATED_DECISION_EVENT_SCHEMA_RELATIVE_PATH,
                AUTHENTICATED_DECISION_EVENT_SCHEMA_URI,
            ),
        )
        for path, schema_uri in expected:
            with self.subTest(path=path):
                schema = json.loads((REPO_ROOT / path).read_text(encoding="utf-8"))
                self.assertEqual(schema_uri, schema["$id"])
                self.assertEqual("object", schema["type"])
                self.assertFalse(schema["additionalProperties"])

    def test_contract_and_binding_mutations_fail_closed(self) -> None:
        widened = deepcopy(self.value)
        widened["activation_effect"]["execution_ready"] = True
        report = validate_development_authenticated_decision_conformance_contract(
            widened,
            repo_root=REPO_ROOT,
        )
        self.assertIn("AUTHENTICATED_DECISION_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(self.value)
        malformed["bindings"]["activation_decision_schema"] = []
        report = validate_development_authenticated_decision_conformance_contract(
            malformed,
            repo_root=REPO_ROOT,
        )
        self.assertIn("AUTHENTICATED_DECISION_BINDING_INVALID", report.codes)

    def test_envelope_is_deterministic_authenticated_and_non_effective(self) -> None:
        second = build_invented_authenticated_activation_decision_envelope(REPO_ROOT)
        self.assertEqual(self.envelope, second)
        report = validate_invented_authenticated_activation_decision_envelope(
            self.envelope,
            repo_root=REPO_ROOT,
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            "PUBLIC_INVENTED_TEST_KEY_NOT_A_SECRET",
            self.envelope["credential_binding"]["credential_class"],
        )
        self.assertFalse(
            self.envelope["authentication"]["actual_identity_verified"]
        )
        self.assertFalse(any(self.envelope["authority"].values()))
        self.assertFalse(
            self.envelope["authorization_token"]["actual_execution_authority"]
        )

    def test_tamper_wrong_key_and_actual_class_are_rejected(self) -> None:
        tampered = deepcopy(self.envelope)
        tampered["authority"]["execution_authorized"] = True
        tampered.pop("content_sha256")
        tampered["content_sha256"] = canonical_json_sha256(tampered)
        report = validate_invented_authenticated_activation_decision_envelope(
            tampered,
            repo_root=REPO_ROOT,
        )
        self.assertIn("AUTHENTICATED_DECISION_SIGNED_DIGEST_INVALID", report.codes)
        self.assertIn("AUTHENTICATED_DECISION_MAC_INVALID", report.codes)
        self.assertIn("AUTHENTICATED_DECISION_FIXTURE_MISMATCH", report.codes)

        report = validate_invented_authenticated_activation_decision_envelope(
            self.envelope,
            repo_root=REPO_ROOT,
            key=b"wrong-public-invented-key",
        )
        self.assertIn("AUTHENTICATED_DECISION_KEY_INVALID", report.codes)

        actual = deepcopy(self.envelope)
        actual["envelope_class"] = "DEVELOPMENT_PILOT_ACTIVATION_DECISION"
        report = validate_invented_authenticated_activation_decision_envelope(
            actual,
            repo_root=REPO_ROOT,
        )
        self.assertIn("AUTHENTICATED_DECISION_FIXTURE_MISMATCH", report.codes)

    def test_external_persistence_is_mode_limited_no_clobber_and_verified(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            receipt = persist_invented_authenticated_activation_decision(
                self.envelope,
                store,
                repo_root=REPO_ROOT,
            )
            destination = Path(receipt.destination)
            self.assertTrue(destination.is_file())
            self.assertEqual(0o600, destination.stat().st_mode & 0o777)
            self.assertTrue(receipt.atomic_no_clobber_publish)
            self.assertTrue(receipt.post_publish_verified)
            self.assertFalse(receipt.actual_decision_persisted)
            with self.assertRaises(AuthenticatedDecisionAuthorizationError):
                persist_invented_authenticated_activation_decision(
                    self.envelope,
                    store,
                    repo_root=REPO_ROOT,
                )

        with self.assertRaises(AuthenticatedDecisionAuthorizationError):
            persist_invented_authenticated_activation_decision(
                self.envelope,
                REPO_ROOT,
                repo_root=REPO_ROOT,
            )

    def test_writer_crash_cleans_temporary_and_unverified_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            with patch(
                "neural_observatory.authenticated_activation.os.fsync",
                side_effect=OSError("invented crash"),
            ):
                with self.assertRaises(AuthenticatedDecisionAuthorizationError):
                    persist_invented_authenticated_activation_decision(
                        self.envelope,
                        store,
                        repo_root=REPO_ROOT,
                    )
            self.assertEqual((), tuple(store.iterdir()))

        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            with patch(
                "neural_observatory.authenticated_activation.os.fsync",
                side_effect=(None, OSError("invented post-link crash")),
            ):
                with self.assertRaises(AuthenticatedDecisionAuthorizationError):
                    persist_invented_authenticated_activation_decision(
                        self.envelope,
                        store,
                        repo_root=REPO_ROOT,
                    )
            self.assertEqual((), tuple(store.iterdir()))

    def test_persisted_single_use_is_atomic_across_threads(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            persist_invented_authenticated_activation_decision(
                self.envelope,
                store,
                repo_root=REPO_ROOT,
            )

            def attempt(index: int) -> bool:
                try:
                    transition_persisted_invented_authenticated_decision(
                        store,
                        repo_root=REPO_ROOT,
                        event_type=AuthenticatedDecisionLifecycleState.CONSUMED,
                        event_id=f"b0-20-concurrent-consume-{index}",
                        actor_id=self.contract.lifecycle_actor_id,
                        observed_at_utc=self.contract.consumed_at_utc,
                    )
                except AuthenticatedDecisionAuthorizationError:
                    return False
                return True

            with ThreadPoolExecutor(max_workers=8) as executor:
                outcomes = list(executor.map(attempt, range(8)))
            self.assertEqual(1, sum(outcomes))
            terminal = json.loads(
                (store / self.contract.terminal_event_filename).read_text(
                    encoding="utf-8"
                )
            )
            self.assertEqual("CONSUMED", terminal["event_type"])
            self.assertFalse(terminal["effect"]["dataset_split_consumed"])
            self.assertFalse(terminal["effect"]["execution_authorized"])

    def test_consume_and_revoke_share_one_terminal_claim(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            persist_invented_authenticated_activation_decision(
                self.envelope,
                store,
                repo_root=REPO_ROOT,
            )

            def attempt(state: AuthenticatedDecisionLifecycleState) -> bool:
                try:
                    transition_persisted_invented_authenticated_decision(
                        store,
                        repo_root=REPO_ROOT,
                        event_type=state,
                        event_id=f"b0-20-competing-{state.value.lower()}",
                        actor_id=self.contract.lifecycle_actor_id,
                        observed_at_utc=(
                            self.contract.consumed_at_utc
                            if state is AuthenticatedDecisionLifecycleState.CONSUMED
                            else self.contract.revoked_at_utc
                        ),
                    )
                except AuthenticatedDecisionAuthorizationError:
                    return False
                return True

            with ThreadPoolExecutor(max_workers=2) as executor:
                outcomes = list(
                    executor.map(
                        attempt,
                        (
                            AuthenticatedDecisionLifecycleState.CONSUMED,
                            AuthenticatedDecisionLifecycleState.REVOKED,
                        ),
                    )
                )
            self.assertEqual(1, sum(outcomes))

    def test_expired_transition_fails_without_marker(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            store = Path(directory)
            persist_invented_authenticated_activation_decision(
                self.envelope,
                store,
                repo_root=REPO_ROOT,
            )
            with self.assertRaises(AuthenticatedDecisionAuthorizationError):
                transition_persisted_invented_authenticated_decision(
                    store,
                    repo_root=REPO_ROOT,
                    event_type=AuthenticatedDecisionLifecycleState.CONSUMED,
                    event_id="b0-20-expired-consume",
                    actor_id=self.contract.lifecycle_actor_id,
                    observed_at_utc=self.contract.valid_until_utc,
                )
            self.assertFalse((store / self.contract.terminal_event_filename).exists())

    def test_aggregate_result_and_split_state_remain_non_authorizing(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = run_development_authenticated_decision_persistence_conformance(
                REPO_ROOT,
                Path(directory),
            )
        self.assertEqual(
            AuthenticatedDecisionConformanceStatus
            .INVENTED_AUTHENTICATED_PERSISTENCE_AND_SINGLE_USE_CONFORMANT,
            result.status,
        )
        value = result.as_mapping()
        self.assertTrue(value["mac_verified"])
        self.assertTrue(value["persistent_single_use_conformant"])
        for field in (
            "actual_identity_verified",
            "actual_decision_issued",
            "execution_authorized",
            "retention_authorized",
            "development_split_consumed",
            "reserved_splits_consumed",
            "execution_ready",
        ):
            self.assertFalse(value[field], field)
        _, split = load_b0_records(REPO_ROOT)
        partitions = dict(split.partitions)
        for role in SplitRole:
            self.assertFalse(partitions[role].consumed, role)
        self.assertEqual(
            value["content_sha256"],
            canonical_json_sha256(
                {key: item for key, item in value.items() if key != "content_sha256"}
            ),
        )


if __name__ == "__main__":
    unittest.main()
