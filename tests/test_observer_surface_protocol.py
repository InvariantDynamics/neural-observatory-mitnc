from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.protocols import (
    ClaimCeiling,
    ExecutionAuthority,
    PROTOCOL_RELATIVE_PATH,
    SPLIT_RELATIVE_PATH,
    SplitRole,
    load_b0_records,
    validate_b0_contract,
    validate_observer_surface_protocol,
    validate_split_manifest,
)


def _json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _resolve(container, path):
    current = container
    for component in path:
        current = current[component]
    return current


def _mutate(document: dict, case: dict, source_documents: dict[str, dict]) -> None:
    path = case["path"]
    parent = _resolve(document, path[:-1])
    key = path[-1]
    operation = case["operation"]
    if operation == "set":
        parent[key] = case["value"]
    elif operation == "remove_value":
        parent[key].remove(case["value"])
    elif operation == "copy_from":
        parent[key] = _resolve(source_documents[case["target"]], case["copy_from"])
    else:
        raise AssertionError(f"unknown fixture operation: {operation}")


class ObserverSurfaceProtocolTests(unittest.TestCase):
    def setUp(self) -> None:
        self.protocol = _json(REPO_ROOT / PROTOCOL_RELATIVE_PATH)
        self.split = _json(REPO_ROOT / SPLIT_RELATIVE_PATH)

    def test_canonical_b0_contract_is_valid(self) -> None:
        report = validate_b0_contract(REPO_ROOT)
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])

    def test_typed_records_preserve_contract_boundaries(self) -> None:
        protocol, split = load_b0_records(REPO_ROOT)
        self.assertEqual(
            ClaimCeiling.SYNTHETIC_ORACLE_FAMILY_ONLY, protocol.claim_ceiling
        )
        self.assertEqual(
            ExecutionAuthority.CONTRACT_ONLY_NO_DATA_GENERATION,
            protocol.execution_authority,
        )
        partitions = dict(split.partitions)
        self.assertFalse(partitions[SplitRole.PRIMARY].consumed)
        self.assertTrue(
            partitions[SplitRole.PRIMARY].requires_explicit_authorization
        )
        self.assertTrue(
            partitions[SplitRole.REPLICATION].requires_explicit_authorization
        )

    def test_closed_schemas_have_expected_identity(self) -> None:
        expected = {
            (
                "development-operational-authorization-workflow-design-v0.1."
                "schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-operational-authorization-workflow-design-v0.1."
                "schema.json"
            ),
            "development-operational-authorization-decision-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-operational-authorization-decision-v0.1.schema.json"
            ),
            (
                "development-activation-transaction-coordinator-conformance-"
                "v0.1.schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-activation-transaction-coordinator-conformance-"
                "v0.1.schema.json"
            ),
            "development-activation-transaction-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-activation-transaction-v0.1.schema.json"
            ),
            "development-activation-transaction-event-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-activation-transaction-event-v0.1.schema.json"
            ),
            (
                "development-authenticated-activation-decision-conformance-v0.1."
                "schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-authenticated-activation-decision-conformance-v0.1."
                "schema.json"
            ),
            (
                "development-authenticated-activation-decision-envelope-v0.1."
                "schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-authenticated-activation-decision-envelope-v0.1."
                "schema.json"
            ),
            (
                "development-authenticated-activation-decision-lifecycle-event-"
                "v0.1.schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-authenticated-activation-decision-lifecycle-event-"
                "v0.1.schema.json"
            ),
            (
                "development-run-bound-preflight-lifecycle-conformance-v0.1."
                "schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-run-bound-preflight-lifecycle-conformance-v0.1."
                "schema.json"
            ),
            "development-run-bound-preflight-receipt-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-run-bound-preflight-receipt-v0.1.schema.json"
            ),
            (
                "development-run-bound-preflight-lifecycle-event-v0.1."
                "schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-run-bound-preflight-lifecycle-event-v0.1."
                "schema.json"
            ),
            "development-pilot-activation-decision-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-pilot-activation-decision-v0.1.schema.json"
            ),
            "development-pilot-activation-request-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-pilot-activation-request-v0.1.schema.json"
            ),
            (
                "development-pilot-activation-receipt-conformance-v0.1."
                "schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-pilot-activation-receipt-conformance-v0.1."
                "schema.json"
            ),
            "development-runtime-preflight-receipt-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-runtime-preflight-receipt-v0.1.schema.json"
            ),
            "development-runtime-preflight-conformance-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-runtime-preflight-conformance-v0.1.schema.json"
            ),
            (
                "development-multi-seed-matrix-runner-conformance-v0.1."
                "schema.json"
            ): (
                "https://schemas.invariantdynamics.io/neural-observatory/"
                "v0.1/development-multi-seed-matrix-runner-conformance-v0.1."
                "schema.json"
            ),
            "development-result-package-conformance-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-result-package-conformance-v0.1.schema.json"
            ),
            "development-pilot-result-package-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-pilot-result-package-v0.1.schema.json"
            ),
            "development-pilot-permutation-amendment-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-pilot-permutation-amendment-v0.1.schema.json"
            ),
            "development-pilot-execution-plan-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-pilot-execution-plan-v0.1.schema.json"
            ),
            "development-numeric-operator-conformance-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-numeric-operator-conformance-v0.1.schema.json"
            ),
            "development-seed-fold-conformance-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-seed-fold-conformance-v0.1.schema.json"
            ),
            "development-degradation-matrix-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-degradation-matrix-v0.1.schema.json"
            ),
            "development-measurement-bundle-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-measurement-bundle-v0.1.schema.json"
            ),
            "development-provider-bridge-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-provider-bridge-v0.1.schema.json"
            ),
            "development-harness-conformance-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-harness-conformance-v0.1.schema.json"
            ),
            "development-pilot-preregistration-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-pilot-preregistration-v0.1.schema.json"
            ),
            "distinguishability-collapse-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "distinguishability-collapse-v0.1.schema.json"
            ),
            "development-measurement-baselines-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-measurement-baselines-v0.1.schema.json"
            ),
            "development-execution-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "development-execution-v0.1.schema.json"
            ),
            "generation-receipt-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "generation-receipt-v0.1.schema.json"
            ),
            "metric-provider-adapter-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "metric-provider-adapter-v0.1.schema.json"
            ),
            "observer-surface-protocol-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "observer-surface-protocol-v0.1.schema.json"
            ),
            "split-manifest-v0.1.schema.json": (
                "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
                "split-manifest-v0.1.schema.json"
            ),
        }
        for filename, schema_id in expected.items():
            schema = _json(REPO_ROOT / "protocols" / "schemas" / filename)
            self.assertEqual(schema_id, schema["$id"])
            self.assertFalse(schema["additionalProperties"])
            self.assertEqual("object", schema["type"])
            if filename == "metric-provider-adapter-v0.1.schema.json":
                for field in ("authority", "report_policy", "evidence_policy"):
                    self.assertFalse(
                        schema["properties"][field]["additionalProperties"]
                    )

    def test_protocol_split_digest_is_bound_to_exact_bytes(self) -> None:
        mutated = deepcopy(self.protocol)
        mutated["split_manifest"]["sha256"] = "0" * 64
        report = validate_observer_surface_protocol(mutated, repo_root=REPO_ROOT)
        self.assertIn("SPLIT_MANIFEST_DIGEST", report.codes)

    def test_negative_control_fixture_cases_fail_closed(self) -> None:
        fixture = _json(
            REPO_ROOT
            / "tests"
            / "fixtures"
            / "observer_surface"
            / "invalid-cases-v0.1.json"
        )
        for case in fixture["cases"]:
            with self.subTest(case=case["id"]):
                documents = {
                    "protocol": deepcopy(self.protocol),
                    "split": deepcopy(self.split),
                }
                target = documents[case["target"]]
                _mutate(target, case, documents)
                if case["target"] == "protocol":
                    report = validate_observer_surface_protocol(target)
                else:
                    report = validate_split_manifest(target)
                self.assertIn(case["expected_code"], report.codes)

    def test_split_roles_are_disjoint_and_unconsumed(self) -> None:
        report = validate_split_manifest(self.split)
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        all_seeds = [
            seed
            for partition in self.split["splits"].values()
            for seed in partition["seeds"]
        ]
        self.assertEqual(len(all_seeds), len(set(all_seeds)))
        self.assertTrue(
            all(
                partition["consumed"] is False
                for partition in self.split["splits"].values()
            )
        )


if __name__ == "__main__":
    unittest.main()
