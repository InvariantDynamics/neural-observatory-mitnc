from __future__ import annotations

from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest


REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from neural_observatory.metrics import (
    ADAPTER_RELATIVE_PATH,
    AdapterStatus,
    DiagnosticStatus,
    MetricReportBinding,
    ProviderIdentity,
    adapt_validated_formal_metrics,
    canonical_json_sha256,
    load_metric_adapter_contract,
    validate_metric_adapter_contract,
)
from neural_observatory.synthetic import generate_development_surface


def _formal_report() -> dict:
    observer_frame = {
        "system": "adapter_sentinel",
        "state": "synthetic_distance_summary",
        "projection": "sentinel_projection",
        "intrinsic_distance_metric": "sentinel_intrinsic_metric",
        "intrinsic_distance_unit": "unitless",
        "frame_distance_metric": "sentinel_frame_metric",
        "frame_distance_unit": "unitless",
        "guidance_coordinate_frame": "oriented_unitless_cartesian_2d",
    }
    calculation_inputs = {
        "expected_distances": [1.0, 2.0],
        "observed_distances": [0.8, 1.6],
        "guidance_vectors": [[1.0, 0.0], [0.0, 1.0]],
    }
    report = {
        "schema_version": "sno.formal_metrics.v1",
        "metric_namespace": "formal_sno_metrics_v1",
        "protocol_id": "sno_formal_metrics_v1_reference_contract",
        "protocol_sha256": (
            "de241a2a32e0799ea6e9555e82d4a607a6e19d2035f7bc82bf88596c4cb5fbe1"
        ),
        "evidence_class": "FORMAL_METRIC_IMPLEMENTATION_CONTRACT",
        "claim_classification": "formal_metric_implementation_not_sno_validity",
        "scientific_claim_ready": False,
        "raw_payloads_embedded": False,
        "calculation_inputs_embedded": True,
        "calculation_input_sha256": canonical_json_sha256(
            {
                "observer_frame": observer_frame,
                "calculation_inputs": calculation_inputs,
            }
        ),
        "observer_frame": observer_frame,
        "calculation_inputs": calculation_inputs,
        "measurement_contract": {"sentinel_only": True},
        "metrics": {
            "PSE_v1": {
                "value": 0.2,
                "direction": "lower_is_better",
                "unit": "dimensionless_mean_relative_distance_error",
            },
            "PS_v1": {
                "value": 0.8,
                "direction": "higher_is_better",
                "unit": "dimensionless_bounded_preservation_score",
            },
            "SO_v1": {
                "value": 0.5,
                "direction": "higher_is_better",
                "unit": "dimensionless_multiplicative_observability_score",
            },
            "LGD_v1": {
                "value": 0.25,
                "direction": "lower_is_better",
                "unit": "dimensionless_mean_relative_local_geodesic_error",
            },
            "LGDisc_v1": {
                "value": 0.1,
                "direction": "lower_is_better",
                "unit": "dimensionless_directional_variance",
            },
        },
        "limitations": [
            "adapter boundary sentinel only; not a provider execution result"
        ],
    }
    return report


def _valid_provider_validation() -> dict:
    return {
        "schema_version": "sno.formal_metrics_validation.v1",
        "evidence_class": "FORMAL_METRIC_IMPLEMENTATION_VALIDATION",
        "claim_classification": "formal_metric_validation_not_sno_validity",
        "valid": True,
        "errors": [],
        "metric_ids": ["LGD_v1", "LGDisc_v1", "PSE_v1", "PS_v1", "SO_v1"],
        "protocol_valid": True,
        "scientific_claim_ready": False,
    }


class SentinelProvider:
    def __init__(
        self,
        identity: ProviderIdentity,
        *,
        validation: dict | None = None,
        error: Exception | None = None,
        identity_error: Exception | None = None,
    ) -> None:
        self._identity = identity
        self.validation = validation or _valid_provider_validation()
        self.error = error
        self.identity_error = identity_error
        self.calls = 0

    @property
    def identity(self) -> ProviderIdentity:
        if self.identity_error is not None:
            raise self.identity_error
        return self._identity

    def validate_formal_report(self, report):
        self.calls += 1
        if self.error is not None:
            raise self.error
        return self.validation


class MetricAdapterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.contract = load_metric_adapter_contract(REPO_ROOT)
        cls.surface = generate_development_surface(REPO_ROOT, seed=1101)
        cls.report = _formal_report()
        cls.binding = MetricReportBinding(
            source_seed=cls.surface.receipt.seed,
            source_generation_payload_sha256=cls.surface.receipt.payload_sha256,
            observer_artifact_id=cls.surface.degradations[0].artifact_id,
            formal_report_sha256=canonical_json_sha256(cls.report),
        )

    def test_frozen_adapter_contract_is_valid_and_bound_to_b0_2(self) -> None:
        path = REPO_ROOT / ADAPTER_RELATIVE_PATH
        value = json.loads(path.read_text(encoding="utf-8"))
        report = validate_metric_adapter_contract(value, repo_root=REPO_ROOT)
        self.assertTrue(report.valid, [issue.render() for issue in report.issues])
        self.assertEqual(
            "cf67b127c4bad0c18ee480664aa2079fb4b6fb68",
            self.contract.provider.reference_revision,
        )
        self.assertEqual(
            ("PSE_v1", "PS_v1", "SO_v1", "LGD_v1", "LGDisc_v1"),
            self.contract.provider.metric_ids,
        )

        mutated = deepcopy(value)
        mutated["authority"]["denied_operations"].remove("score_primary")
        report = validate_metric_adapter_contract(mutated, repo_root=REPO_ROOT)
        self.assertIn("METRIC_ADAPTER_CONTRACT_MISMATCH", report.codes)

        malformed = deepcopy(value)
        malformed["bindings"]["development_execution_contract"] = []
        report = validate_metric_adapter_contract(malformed, repo_root=REPO_ROOT)
        self.assertIn("METRIC_ADAPTER_EXECUTION_BINDING", report.codes)

    def test_valid_provider_maps_two_metrics_and_requires_one_abstention(self) -> None:
        provider = SentinelProvider(self.contract.provider)
        result = adapt_validated_formal_metrics(
            REPO_ROOT,
            source_receipt=self.surface.receipt,
            report_binding=self.binding,
            provider=provider,
            formal_report=self.report,
        )
        self.assertEqual(1, provider.calls)
        self.assertTrue(result.provider_conformant)
        self.assertEqual(result.expected_provider, result.observed_provider)
        self.assertEqual(
            AdapterStatus.PARTIAL_WITH_REQUIRED_ABSTENTION, result.status
        )
        diagnostics = {item.bci_metric_id: item for item in result.diagnostics}
        self.assertEqual(0.8, diagnostics["projection_shadow_fidelity"].value)
        self.assertEqual(0.25, diagnostics["local_geodesic_distortion"].value)
        collapse = diagnostics["distinguishability_collapse_rate"]
        self.assertIsNone(collapse.value)
        self.assertEqual(
            DiagnosticStatus.ABSTAIN_NO_CANONICAL_PROVIDER_MAPPING,
            collapse.status,
        )
        self.assertEqual("NONE", result.scientific_claim_authority)
        self.assertFalse(result.raw_payloads_embedded)
        serialized = json.dumps(result.as_mapping(), sort_keys=True)
        for forbidden in (
            "calculation_inputs",
            "expected_distances",
            "observed_distances",
            "guidance_vectors",
        ):
            self.assertNotIn(forbidden, serialized)

    def test_provider_identity_mismatch_abstains_without_calling_provider(self) -> None:
        providers = (
            SentinelProvider(
                replace(
                    self.contract.provider,
                    reference_revision="0" * 40,
                )
            ),
            SentinelProvider(
                self.contract.provider,
                identity_error=RuntimeError("sentinel identity failure"),
            ),
        )
        for provider in providers:
            with self.subTest(provider=provider):
                result = adapt_validated_formal_metrics(
                    REPO_ROOT,
                    source_receipt=self.surface.receipt,
                    report_binding=self.binding,
                    provider=provider,
                    formal_report=self.report,
                )
                self.assertEqual(0, provider.calls)
                self.assertFalse(result.provider_conformant)
                self.assertEqual(
                    AdapterStatus.ABSTAIN_PROVIDER_INVALID, result.status
                )
                self.assertTrue(
                    any(
                        issue.startswith("PROVIDER_IDENTITY_")
                        for issue in result.issues
                    )
                )
                self.assertTrue(
                    all(item.value is None for item in result.diagnostics)
                )

    def test_invalid_provider_validation_or_exception_abstains_all(self) -> None:
        invalid_validation = _valid_provider_validation()
        invalid_validation["valid"] = False
        invalid_validation["errors"] = ["sentinel_failure"]
        providers = (
            SentinelProvider(
                self.contract.provider,
                validation=invalid_validation,
            ),
            SentinelProvider(
                self.contract.provider,
                error=RuntimeError("sentinel provider failure"),
            ),
        )
        for provider in providers:
            with self.subTest(provider=provider):
                result = adapt_validated_formal_metrics(
                    REPO_ROOT,
                    source_receipt=self.surface.receipt,
                    report_binding=self.binding,
                    provider=provider,
                    formal_report=self.report,
                )
                self.assertFalse(result.provider_conformant)
                self.assertTrue(result.issues)
                self.assertTrue(all(item.value is None for item in result.diagnostics))

    def test_report_value_and_lineage_tampering_abstain_all(self) -> None:
        cases = []
        invalid_report = deepcopy(self.report)
        invalid_report["metrics"]["PS_v1"]["value"] = 0.7
        cases.append((invalid_report, self.binding))
        invalid_calculation_binding = deepcopy(self.report)
        invalid_calculation_binding["calculation_input_sha256"] = "0" * 64
        cases.append((invalid_calculation_binding, self.binding))
        nonfinite_report = deepcopy(self.report)
        nonfinite_report["metrics"]["LGD_v1"]["value"] = 10**400
        cases.append((nonfinite_report, self.binding))
        unencodable_report = deepcopy(self.report)
        unencodable_report["calculation_inputs"]["cycle"] = unencodable_report
        cases.append((unencodable_report, self.binding))
        cases.append(
            (
                self.report,
                replace(self.binding, source_generation_payload_sha256="0" * 64),
            )
        )
        for report, binding in cases:
            with self.subTest(binding=binding):
                provider = SentinelProvider(self.contract.provider)
                result = adapt_validated_formal_metrics(
                    REPO_ROOT,
                    source_receipt=self.surface.receipt,
                    report_binding=binding,
                    provider=provider,
                    formal_report=report,
                )
                self.assertFalse(result.provider_conformant)
                self.assertTrue(all(item.value is None for item in result.diagnostics))


if __name__ == "__main__":
    unittest.main()
