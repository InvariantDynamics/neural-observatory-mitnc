"""B0.6 development-pilot preregistration contract validation."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any

from .baselines import (
    BASELINE_RELATIVE_PATH,
    load_development_baseline_contract,
)
from .distinguishability import (
    COLLAPSE_RELATIVE_PATH,
    load_distinguishability_collapse_contract,
)
from .execution import (
    EXECUTION_RELATIVE_PATH,
    load_development_execution_contract,
)
from .metrics import (
    ADAPTER_RELATIVE_PATH,
    canonical_json_sha256,
    load_metric_adapter_contract,
)
from .protocols import (
    PROTOCOL_RELATIVE_PATH,
    SPLIT_RELATIVE_PATH,
    ProtocolIssue,
    ProtocolValidationReport,
    cached_contract_load,
    file_sha256,
    validate_b0_contract,
)


PILOT_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-pilot-preregistration-v0.1.schema.json"
)
PILOT_RELATIVE_PATH = Path(
    "protocols/b0/development-pilot-preregistration-v0.1.json"
)
EXPECTED_PILOT_CANONICAL_SHA256 = (
    "910f95cf647ea240effb1e681810a5d551ed5d42f34f0071527dd7963c0f8ac2"
)
PILOT_STRUCTURAL_METRICS = (
    "projection_shadow_fidelity",
    "local_geodesic_distortion",
    "distinguishability_collapse_rate",
)
PILOT_MEASUREMENT_BASELINES = (
    "signal_to_noise_ratio",
    "effective_rank",
    "random_projection_reconstruction_error",
)
PILOT_DECODER_FAMILIES = ("ridge_linear", "kalman_filter")


@dataclass(frozen=True, slots=True)
class DevelopmentPilotPreregistration:
    contract_id: str
    question: str
    structural_metrics: tuple[str, ...]
    measurement_baselines: tuple[str, ...]
    decoder_families: tuple[str, ...]
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


def validate_development_pilot_preregistration(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    """Validate the frozen B0.6 design and every live upstream binding."""

    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="PILOT_CONTRACT_TYPE",
                    path="$",
                    message="must be an object",
                ),
            )
        )
    try:
        actual_sha256 = canonical_json_sha256(value)
    except (TypeError, ValueError) as exc:
        actual_sha256 = ""
        issues.append(
            ProtocolIssue(
                code="PILOT_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_PILOT_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="PILOT_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.6 preregistration; "
                    f"expected={EXPECTED_PILOT_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )

    if repo_root is not None:
        root = repo_root.resolve()
        b0_report = validate_b0_contract(root)
        issues.extend(b0_report.issues)
        try:
            execution_contract = load_development_execution_contract(root)
            load_metric_adapter_contract(root)
            load_distinguishability_collapse_contract(root)
            load_development_baseline_contract(root)
            bindings = value["bindings"]
            split_policy = value["split_policy"]
            bundle = value["measurement_bundle"]
            decoder_pilot = value["decoder_pilot"]
            meta_model = value["meta_model"]
            b0_protocol = json.loads(
                (root / PROTOCOL_RELATIVE_PATH).read_text(encoding="utf-8")
            )
            split_manifest = json.loads(
                (root / SPLIT_RELATIVE_PATH).read_text(encoding="utf-8")
            )
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="PILOT_UPSTREAM_INVALID",
                    path="$",
                    message=f"cannot validate upstream contracts: {exc}",
                )
            )
        else:
            expected_bindings = {
                "observer_surface_protocol": PROTOCOL_RELATIVE_PATH,
                "split_manifest": SPLIT_RELATIVE_PATH,
                "development_execution_contract": EXECUTION_RELATIVE_PATH,
                "metric_provider_adapter_contract": ADAPTER_RELATIVE_PATH,
                "distinguishability_collapse_contract": COLLAPSE_RELATIVE_PATH,
                "measurement_baseline_contract": BASELINE_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(
                expected_bindings
            ):
                issues.append(
                    ProtocolIssue(
                        code="PILOT_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the six frozen bindings",
                    )
                )
            else:
                for name, relative_path in expected_bindings.items():
                    binding = bindings[name]
                    actual_digest = file_sha256(root / relative_path)
                    if not isinstance(binding, Mapping) or binding != {
                        "path": relative_path.as_posix(),
                        "sha256": actual_digest,
                    }:
                        issues.append(
                            ProtocolIssue(
                                code="PILOT_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )

            expected_structural = tuple(
                b0_protocol["measurements"]["structural_metrics"]
            )
            expected_baselines = tuple(
                b0_protocol["measurements"]["measurement_baselines"]
            )
            expected_decoders = tuple(b0_protocol["decoder_policy"]["baselines"])
            if not isinstance(bundle, Mapping) or set(
                bundle.get("structural_features", {})
            ) != set(expected_structural):
                issues.append(
                    ProtocolIssue(
                        code="PILOT_MEASUREMENT_COVERAGE_INVALID",
                        path="$.measurement_bundle.structural_features",
                        message="must cover the exact B0.1 structural metrics",
                    )
                )
            if not isinstance(bundle, Mapping) or tuple(
                bundle.get("baseline_features", ())
            ) != expected_baselines:
                issues.append(
                    ProtocolIssue(
                        code="PILOT_MEASUREMENT_COVERAGE_INVALID",
                        path="$.measurement_bundle.baseline_features",
                        message="must cover the exact B0.1 measurement baselines",
                    )
                )
            if not isinstance(decoder_pilot, Mapping) or set(
                decoder_pilot.get("models", {})
            ) != set(expected_decoders):
                issues.append(
                    ProtocolIssue(
                        code="PILOT_DECODER_COVERAGE_INVALID",
                        path="$.decoder_pilot.models",
                        message="must cover the exact B0.1 decoder families",
                    )
                )
            if not isinstance(decoder_pilot, Mapping):
                temporal_partition: Any = None
            else:
                temporal_partition = decoder_pilot.get("temporal_partition")
                if (
                    decoder_pilot.get("required_surface_steps")
                    != execution_contract.generator.default_steps
                ):
                    issues.append(
                        ProtocolIssue(
                            code="PILOT_TEMPORAL_PARTITION_INVALID",
                            path="$.decoder_pilot.required_surface_steps",
                            message="must use the frozen B0.2 default surface length",
                        )
                    )
            temporal_degradation = next(
                (
                    degradation
                    for degradation in b0_protocol["observer_family"][
                        "degradations"
                    ]
                    if degradation.get("kind") == "temporal_aggregation"
                ),
                None,
            )
            maximum_window = (
                max(temporal_degradation.get("levels", ()))
                if isinstance(temporal_degradation, Mapping)
                and temporal_degradation.get("levels")
                else None
            )
            purge_width = (
                temporal_partition.get("purge_width_steps")
                if isinstance(temporal_partition, Mapping)
                else None
            )
            if (
                not isinstance(temporal_partition, Mapping)
                or temporal_partition.get("maximum_observation_window_steps")
                != maximum_window
                or not isinstance(maximum_window, int)
                or not isinstance(purge_width, int)
                or purge_width < maximum_window
            ):
                issues.append(
                    ProtocolIssue(
                        code="PILOT_TEMPORAL_PARTITION_INVALID",
                        path="$.decoder_pilot.temporal_partition",
                        message=(
                            "purges must cover the maximum frozen temporal "
                            "observation window"
                        ),
                    )
                )
            if not isinstance(bundle, Mapping) or bundle.get(
                "outcome"
            ) != b0_protocol["measurements"]["decoder_outcome"]:
                issues.append(
                    ProtocolIssue(
                        code="PILOT_OUTCOME_INVALID",
                        path="$.measurement_bundle.outcome",
                        message="must match the frozen B0.1 decoder outcome",
                    )
                )

            development = split_manifest["splits"]["development"]
            if not isinstance(split_policy, Mapping) or tuple(
                split_policy.get("development_seeds", ())
            ) != tuple(development["seeds"]):
                issues.append(
                    ProtocolIssue(
                        code="PILOT_SPLIT_INVALID",
                        path="$.split_policy.development_seeds",
                        message="must match the frozen development partition",
                    )
                )
            if not isinstance(meta_model, Mapping) or meta_model.get(
                "fold_count"
            ) != len(development["seeds"]):
                issues.append(
                    ProtocolIssue(
                        code="PILOT_SPLIT_INVALID",
                        path="$.meta_model.fold_count",
                        message="must equal the frozen development seed count",
                    )
                )
            if any(
                partition.get("consumed") is not False
                for partition in split_manifest["splits"].values()
            ):
                issues.append(
                    ProtocolIssue(
                        code="PILOT_SPLIT_INVALID",
                        path="$.split_policy",
                        message="B0.6 requires every frozen split to be unconsumed",
                    )
                )

    return ProtocolValidationReport(tuple(issues))


def load_development_pilot_preregistration(
    repo_root: Path,
) -> DevelopmentPilotPreregistration:
    def _load(root: Path) -> DevelopmentPilotPreregistration:
        value = json.loads(
            (root / PILOT_RELATIVE_PATH).read_text(encoding="utf-8")
        )
        report = validate_development_pilot_preregistration(
            value, repo_root=root
        )
        if not report.valid:
            rendered = "; ".join(issue.render() for issue in report.issues)
            raise ValueError(
                f"invalid B0.6 development-pilot preregistration: {rendered}"
            )
        return DevelopmentPilotPreregistration(
            contract_id=value["contract_id"],
            question=value["hypothesis"]["question"],
            structural_metrics=PILOT_STRUCTURAL_METRICS,
            measurement_baselines=PILOT_MEASUREMENT_BASELINES,
            decoder_families=PILOT_DECODER_FAMILIES,
            execution_authority=value["authority"]["execution_authority"],
            evidence_class=value["evidence_policy"]["evidence_class"],
            scientific_claim_authority=value["evidence_policy"][
                "scientific_claim_authority"
            ],
        )

    return cached_contract_load("b0.6_pilot", repo_root, _load)
