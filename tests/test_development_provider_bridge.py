from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
import math
from pathlib import Path
import sys
import unittest
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[1]
PROVIDER_REPO = REPO_ROOT.parent / "neural-geometry"
sys.path.insert(0, str(REPO_ROOT / "src"))

import neural_observatory.provider_bridge as bridge_module
from neural_observatory.metrics import AdapterStatus, DiagnosticStatus
from neural_observatory.harness import run_development_harness_sentinel
from neural_observatory.protocols import ProtocolValidationReport
from neural_observatory.provider_bridge import (
    BRIDGE_RELATIVE_PATH,
    BRIDGE_SCHEMA_URI,
    PAIR_COUNT,
    PinnedNeuralGeometryProvider,
    ProviderBridgeAuthorizationError,
    ProviderBridgeStatus,
    build_training_block_formal_request,
    load_development_provider_bridge_contract,
    run_development_provider_bridge_sentinel,
    validate_development_provider_bridge_contract,
)
from neural_observatory.synthetic import generate_development_surface


class DevelopmentProviderBridgeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract_value = json.loads(
            (REPO_ROOT / BRIDGE_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        cls.contract = load_development_provider_bridge_contract(REPO_ROOT)
        cls.surface = generate_development_surface(
            REPO_ROOT, seed=1101, steps=96
        )

    def test_frozen_contract_is_valid_bound_and_narrow(self) -> None:
        report = validate_development_provider_bridge_contract(
            self.contract_value, repo_root=REPO_ROOT
        )
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(1101, self.contract.seed)
        self.assertEqual(96, self.contract.surface_steps)
        self.assertEqual("channel_loss", self.contract.artifact_kind)
        self.assertEqual(0.5, self.contract.artifact_level)
        self.assertEqual(0, self.contract.train_start)
        self.assertEqual(48, self.contract.train_end)
        self.assertEqual("NONE", self.contract.scientific_claim_authority)

        mutated = deepcopy(self.contract_value)
        mutated["authority"]["denied_operations"].remove(
            "run_complete_development_pilot"
        )
        report = validate_development_provider_bridge_contract(
            mutated, repo_root=REPO_ROOT
        )
        self.assertIn("PROVIDER_BRIDGE_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(self.contract_value)
        malformed["bindings"]["harness_conformance_contract"] = []
        report = validate_development_provider_bridge_contract(
            malformed, repo_root=REPO_ROOT
        )
        self.assertIn("PROVIDER_BRIDGE_BINDING_INVALID", report.codes)

    def test_schema_freezes_every_provider_bridge_section(self) -> None:
        schema = json.loads(
            (
                REPO_ROOT
                / "protocols"
                / "schemas"
                / "development-provider-bridge-v0.1.schema.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(BRIDGE_SCHEMA_URI, schema["$id"])
        self.assertFalse(schema["additionalProperties"])
        for section in (
            "sentinel_scope",
            "training_support",
            "provider_execution",
            "formal_metric_inputs",
            "adaptation",
            "authority",
            "output_policy",
            "evidence_policy",
        ):
            with self.subTest(section=section):
                self.assertEqual(
                    self.contract_value[section],
                    schema["properties"][section]["const"],
                )

    @unittest.skipUnless(
        (PROVIDER_REPO / ".git").exists(),
        "exact Neural Geometry sibling checkout is required",
    )
    def test_pinned_provider_verifies_exact_git_objects(self) -> None:
        identity = bridge_module.load_metric_adapter_contract(
            REPO_ROOT
        ).provider
        provider = PinnedNeuralGeometryProvider(PROVIDER_REPO, identity)
        provider.verify()
        self.assertEqual(
            "cf67b127c4bad0c18ee480664aa2079fb4b6fb68",
            provider.identity.reference_revision,
        )
        self.assertEqual(
            "0b4e0400a096a7f838a7e8bc479258ef94bc3d7a5f55435ab35c8853df48ce52",
            provider.identity.implementation_sha256,
        )
        self.assertEqual(
            "de241a2a32e0799ea6e9555e82d4a607a6e19d2035f7bc82bf88596c4cb5fbe1",
            provider.identity.protocol_canonical_sha256,
        )

    def test_request_is_exact_training_pair_support_with_declared_controls(self) -> None:
        request = build_training_block_formal_request(
            REPO_ROOT, surface=self.surface
        )
        arguments = request.provider_arguments
        self.assertEqual(PAIR_COUNT, request.pair_count)
        self.assertEqual(1128, len(arguments["evaluation_pair_ids"]))
        self.assertEqual(1128, len(arguments["expected_distances"]))
        self.assertEqual(1128, len(arguments["observed_distances"]))
        self.assertEqual("train_pair_000_001", arguments["evaluation_pair_ids"][0])
        self.assertEqual("train_pair_046_047", arguments["evaluation_pair_ids"][-1])
        self.assertIn(
            request.training_block_payload_sha256,
            arguments["evaluation_support_id"],
        )
        self.assertEqual("commensurate_units", arguments["scale_policy"])
        self.assertEqual([], arguments["calibration_pair_ids"])
        self.assertFalse(arguments["topology_preserved"])
        self.assertEqual(
            arguments["stability_observed_distance_sets"][0],
            arguments["stability_observed_distance_sets"][1],
        )
        self.assertGreater(request.local_radius, 0.0)
        self.assertTrue(math.isfinite(request.local_radius))
        harness_result = run_development_harness_sentinel(
            REPO_ROOT, surface=self.surface
        )
        self.assertEqual(
            harness_result.training_block_baselines.block_payload_sha256,
            request.training_block_payload_sha256,
        )

    def test_future_values_do_not_enter_distance_or_radius_calculation(self) -> None:
        original = build_training_block_formal_request(
            REPO_ROOT, surface=self.surface
        )
        latent = self.surface.oracle.latent_system
        artifact_index = next(
            index
            for index, item in enumerate(self.surface.degradations)
            if item.kind == "channel_loss" and item.level == 0.5
        )
        artifact = self.surface.degradations[artifact_index]
        future_latent = replace(
            latent,
            states=(
                *latent.states[:48],
                *tuple(
                    tuple(value + 1000.0 for value in row)
                    for row in latent.states[48:]
                ),
            ),
        )
        future_artifact = replace(
            artifact,
            observations=(
                *artifact.observations[:48],
                *tuple(
                    tuple(value - 1000.0 for value in row)
                    for row in artifact.observations[48:]
                ),
            ),
        )
        degradations = list(self.surface.degradations)
        degradations[artifact_index] = future_artifact
        mutated = replace(
            self.surface,
            oracle=replace(
                self.surface.oracle, latent_system=future_latent
            ),
            degradations=tuple(degradations),
        )
        with patch.object(
            bridge_module,
            "validate_development_surface",
            return_value=ProtocolValidationReport(()),
        ):
            candidate = build_training_block_formal_request(
                REPO_ROOT, surface=mutated
            )
        for key in (
            "expected_distances",
            "observed_distances",
            "evaluation_pair_ids",
            "local_radius",
            "stability_observed_distance_sets",
        ):
            self.assertEqual(
                original.provider_arguments[key],
                candidate.provider_arguments[key],
            )
        self.assertEqual(original.local_radius, candidate.local_radius)
        self.assertNotEqual(
            original.observer_artifact_sha256,
            candidate.observer_artifact_sha256,
        )

    @unittest.skipUnless(
        (PROVIDER_REPO / ".git").exists(),
        "exact Neural Geometry sibling checkout is required",
    )
    def test_bridge_executes_adapts_and_emits_aggregate_only(self) -> None:
        first = run_development_provider_bridge_sentinel(
            REPO_ROOT,
            surface=self.surface,
            provider_repository=PROVIDER_REPO,
        )
        repeated = run_development_provider_bridge_sentinel(
            REPO_ROOT,
            surface=self.surface,
            provider_repository=PROVIDER_REPO,
        )
        self.assertEqual(first, repeated)
        self.assertEqual(
            ProviderBridgeStatus.MEASURED_PROVIDER_BRIDGE_CONFORMANCE,
            first.status,
        )
        self.assertTrue(first.provider_verified)
        self.assertEqual(PAIR_COUNT, first.pair_count)
        self.assertIsNotNone(first.formal_report_sha256)
        self.assertIsNotNone(first.provider_validation_sha256)
        self.assertIsNotNone(first.adapted_result)
        assert first.adapted_result is not None
        self.assertEqual(
            AdapterStatus.PARTIAL_WITH_REQUIRED_ABSTENTION,
            first.adapted_result.status,
        )
        diagnostics = {
            item.bci_metric_id: item
            for item in first.adapted_result.diagnostics
        }
        for metric_id in (
            "projection_shadow_fidelity",
            "local_geodesic_distortion",
        ):
            self.assertEqual(
                DiagnosticStatus.ADAPTED_PROVIDER_METRIC,
                diagnostics[metric_id].status,
            )
            self.assertIsNotNone(diagnostics[metric_id].value)
            self.assertTrue(math.isfinite(diagnostics[metric_id].value))
        self.assertEqual(
            DiagnosticStatus.ABSTAIN_NO_CANONICAL_PROVIDER_MAPPING,
            diagnostics["distinguishability_collapse_rate"].status,
        )
        self.assertIsNone(diagnostics["distinguishability_collapse_rate"].value)

        mapping = first.as_mapping()
        self.assertFalse(mapping["raw_observations_embedded"])
        self.assertFalse(mapping["latent_states_embedded"])
        self.assertFalse(mapping["calculation_inputs_embedded"])
        self.assertFalse(mapping["formal_report_embedded"])
        self.assertEqual("NONE", mapping["scientific_claim_authority"])
        serialized = json.dumps(mapping, sort_keys=True)
        for forbidden in (
            '"expected_distances"',
            '"observed_distances"',
            '"evaluation_pair_ids"',
            '"guidance_vectors"',
            '"observations"',
            '"states"',
            '"formal_report"',
        ):
            self.assertNotIn(forbidden, serialized)

    def test_wrong_repository_abstains_and_wrong_surface_is_rejected(self) -> None:
        result = run_development_provider_bridge_sentinel(
            REPO_ROOT,
            surface=self.surface,
            provider_repository=REPO_ROOT,
        )
        self.assertEqual(
            ProviderBridgeStatus.ABSTAIN_PROVIDER_BRIDGE_INVALID,
            result.status,
        )
        self.assertFalse(result.provider_verified)
        self.assertIsNone(result.adapted_result)
        self.assertIsNone(result.formal_report_sha256)

        wrong_seed = generate_development_surface(
            REPO_ROOT, seed=1102, steps=96
        )
        with self.assertRaisesRegex(
            ProviderBridgeAuthorizationError, "exact development"
        ):
            run_development_provider_bridge_sentinel(
                REPO_ROOT,
                surface=wrong_seed,
                provider_repository=PROVIDER_REPO,
            )
        self.assertFalse(
            hasattr(bridge_module, "run_complete_development_pilot")
        )
        self.assertFalse(
            hasattr(bridge_module, "fit_incremental_prediction_meta_model")
        )


if __name__ == "__main__":
    unittest.main()
