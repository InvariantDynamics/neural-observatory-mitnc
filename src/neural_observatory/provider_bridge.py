"""B0.8 exact-revision formal-metric provider bridge conformance sentinel."""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256
import json
import math
from pathlib import Path
import subprocess
import sys
import tempfile
from typing import Any

from .harness import (
    HARNESS_RELATIVE_PATH,
    TRAIN_END,
    TRAIN_START,
    load_development_harness_contract,
)
from .metrics import (
    ADAPTER_RELATIVE_PATH,
    AdapterStatus,
    MetricAdapterResult,
    MetricReportBinding,
    ProviderIdentity,
    adapt_validated_formal_metrics,
    canonical_json_sha256,
    load_metric_adapter_contract,
)
from .pilot import PILOT_RELATIVE_PATH, load_development_pilot_preregistration
from .protocols import ProtocolIssue, ProtocolValidationReport, file_sha256
from .synthetic import (
    DevelopmentSurface,
    ObservationArtifact,
    validate_development_surface,
)


BRIDGE_SCHEMA_URI = (
    "https://schemas.invariantdynamics.io/neural-observatory/v0.1/"
    "development-provider-bridge-v0.1.schema.json"
)
BRIDGE_RELATIVE_PATH = Path(
    "protocols/b0/development-provider-bridge-v0.1.json"
)
EXPECTED_BRIDGE_CANONICAL_SHA256 = (
    "cacded327a7caa3ace02d2c6b2fe4f894c9651d95efe38b44859c15c06eb7757"
)
PROVIDER_SUPPORT_PATHS = (
    "src/neural_geometry/artifact_io.py",
    "src/neural_geometry/cli_validation.py",
)
PAIR_COUNT = (TRAIN_END - TRAIN_START) * (TRAIN_END - TRAIN_START - 1) // 2


class ProviderBridgeStatus(str, Enum):
    MEASURED_PROVIDER_BRIDGE_CONFORMANCE = (
        "MEASURED_PROVIDER_BRIDGE_CONFORMANCE"
    )
    ABSTAIN_PROVIDER_BRIDGE_INVALID = "ABSTAIN_PROVIDER_BRIDGE_INVALID"


class ProviderBridgeAuthorizationError(ValueError):
    """Raised when a request exceeds the exact B0.8 sentinel authority."""


class ProviderExecutionError(RuntimeError):
    """Raised when the pinned provider cannot be verified or executed."""


@dataclass(frozen=True, slots=True)
class ProviderBridgeContract:
    contract_id: str
    seed: int
    surface_steps: int
    artifact_kind: str
    artifact_level: float
    train_start: int
    train_end: int
    execution_authority: str
    evidence_class: str
    scientific_claim_authority: str


@dataclass(frozen=True, slots=True)
class FormalMetricRequest:
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    observer_artifact_sha256: str
    training_block_payload_sha256: str
    pair_count: int
    local_radius: float
    provider_arguments: Mapping[str, Any]


@dataclass(frozen=True, slots=True)
class ProviderBridgeResult:
    schema_version: str
    contract_id: str
    contract_sha256: str
    status: ProviderBridgeStatus
    source_seed: int
    source_generation_payload_sha256: str
    observer_artifact_id: str
    observer_artifact_sha256: str
    training_block_payload_sha256: str
    pair_count: int
    local_radius: float | None
    provider_identity: ProviderIdentity
    provider_verified: bool
    formal_report_sha256: str | None
    provider_validation_sha256: str | None
    adapted_result: MetricAdapterResult | None
    issues: tuple[str, ...]
    raw_observations_embedded: bool
    latent_states_embedded: bool
    calculation_inputs_embedded: bool
    formal_report_embedded: bool
    evidence_class: str
    scientific_claim_authority: str

    def as_mapping(self) -> dict[str, Any]:
        return {
            "schema_version": self.schema_version,
            "contract_id": self.contract_id,
            "contract_sha256": self.contract_sha256,
            "status": self.status.value,
            "source_seed": self.source_seed,
            "source_generation_payload_sha256": (
                self.source_generation_payload_sha256
            ),
            "observer_artifact_id": self.observer_artifact_id,
            "observer_artifact_sha256": self.observer_artifact_sha256,
            "training_block_payload_sha256": (
                self.training_block_payload_sha256
            ),
            "pair_count": self.pair_count,
            "local_radius": self.local_radius,
            "provider_identity": self.provider_identity.as_mapping(),
            "provider_verified": self.provider_verified,
            "formal_report_sha256": self.formal_report_sha256,
            "provider_validation_sha256": self.provider_validation_sha256,
            "adapted_result": (
                None
                if self.adapted_result is None
                else self.adapted_result.as_mapping()
            ),
            "issues": list(self.issues),
            "raw_observations_embedded": self.raw_observations_embedded,
            "latent_states_embedded": self.latent_states_embedded,
            "calculation_inputs_embedded": self.calculation_inputs_embedded,
            "formal_report_embedded": self.formal_report_embedded,
            "evidence_class": self.evidence_class,
            "scientific_claim_authority": self.scientific_claim_authority,
        }


def _sha256_bytes(value: bytes) -> str:
    return sha256(value).hexdigest()


def _git(
    repository: Path,
    arguments: Sequence[str],
    *,
    input_bytes: bytes | None = None,
) -> bytes:
    try:
        completed = subprocess.run(
            ["git", *arguments],
            cwd=repository,
            input=input_bytes,
            check=True,
            capture_output=True,
            timeout=20,
        )
    except (OSError, subprocess.CalledProcessError, subprocess.TimeoutExpired) as exc:
        raise ProviderExecutionError(
            f"pinned provider Git operation failed: {arguments[0]}"
        ) from exc
    return completed.stdout


class PinnedNeuralGeometryProvider:
    """Load and execute only the provider bytes named by the B0.3 identity."""

    def __init__(self, repository: Path, identity: ProviderIdentity) -> None:
        self._repository = repository.expanduser().resolve()
        self._identity = identity
        self._verified_blobs: dict[str, bytes] | None = None
        self._validated_reports: dict[str, Mapping[str, Any]] = {}

    @property
    def identity(self) -> ProviderIdentity:
        return self._identity

    def verify(self) -> None:
        if not self._repository.is_dir():
            raise ProviderExecutionError("provider repository is not a directory")
        remote = _git(
            self._repository, ("remote", "get-url", "origin")
        ).decode("utf-8").strip()
        if remote != self._identity.owner_repository:
            raise ProviderExecutionError("provider repository remote mismatch")
        _git(
            self._repository,
            ("cat-file", "-e", f"{self._identity.reference_revision}^{{commit}}"),
        )
        implementation = self._blob(self._identity.implementation_path)
        protocol = self._blob(self._identity.protocol_path)
        if _sha256_bytes(implementation) != self._identity.implementation_sha256:
            raise ProviderExecutionError("provider implementation digest mismatch")
        if _sha256_bytes(protocol) != self._identity.protocol_file_sha256:
            raise ProviderExecutionError("provider protocol file digest mismatch")
        try:
            protocol_value = json.loads(protocol)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderExecutionError("provider protocol is not valid JSON") from exc
        if canonical_json_sha256(protocol_value) != (
            self._identity.protocol_canonical_sha256
        ):
            raise ProviderExecutionError("provider protocol canonical digest mismatch")
        support = {path: self._blob(path) for path in PROVIDER_SUPPORT_PATHS}
        self._verified_blobs = {
            self._identity.implementation_path: implementation,
            self._identity.protocol_path: protocol,
            **support,
        }

    def _blob(self, relative_path: str) -> bytes:
        if not relative_path or relative_path.startswith("/") or ".." in Path(
            relative_path
        ).parts:
            raise ProviderExecutionError("provider path is unsafe")
        return _git(
            self._repository,
            ("show", f"{self._identity.reference_revision}:{relative_path}"),
        )

    def _execute(self, payload: Mapping[str, Any]) -> Mapping[str, Any]:
        if self._verified_blobs is None:
            self.verify()
        assert self._verified_blobs is not None
        driver = """
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path.cwd()))
from neural_geometry.formal_metrics import (
    build_formal_sno_metrics,
    validate_formal_sno_metrics,
)

payload = json.load(sys.stdin)
protocol = json.loads(Path(payload["protocol_path"]).read_text(encoding="utf-8"))
if payload["action"] == "build_and_validate":
    report = build_formal_sno_metrics(**payload["arguments"])
    output = {
        "report": report,
        "validation": validate_formal_sno_metrics(report, protocol=protocol),
    }
elif payload["action"] == "build_and_validate_batch":
    results = []
    for arguments in payload["arguments_list"]:
        report = build_formal_sno_metrics(**arguments)
        results.append(
            {
                "report": report,
                "validation": validate_formal_sno_metrics(
                    report, protocol=protocol
                ),
            }
        )
    output = {"results": results}
elif payload["action"] == "validate":
    output = {
        "validation": validate_formal_sno_metrics(
            payload["report"], protocol=protocol
        )
    }
else:
    raise ValueError("unsupported provider action")
json.dump(output, sys.stdout, allow_nan=False, separators=(",", ":"), sort_keys=True)
"""
        with tempfile.TemporaryDirectory(prefix="neural-observatory-b0-8-") as raw:
            root = Path(raw)
            source_root = root / "src"
            package_root = source_root / "neural_geometry"
            package_root.mkdir(parents=True)
            (package_root / "__init__.py").write_text("", encoding="utf-8")
            for relative_path, blob in self._verified_blobs.items():
                destination = root / relative_path
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(blob)
            invocation = dict(payload)
            invocation["protocol_path"] = str(
                root / self._identity.protocol_path
            )
            encoded = json.dumps(
                invocation,
                allow_nan=False,
                separators=(",", ":"),
                sort_keys=True,
            ).encode("utf-8")
            try:
                completed = subprocess.run(
                    [sys.executable, "-I", "-c", driver],
                    cwd=source_root,
                    input=encoded,
                    check=True,
                    capture_output=True,
                    timeout=60,
                )
            except (
                OSError,
                subprocess.CalledProcessError,
                subprocess.TimeoutExpired,
            ) as exc:
                raise ProviderExecutionError(
                    "exact-revision provider subprocess failed"
                ) from exc
        try:
            output = json.loads(completed.stdout)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ProviderExecutionError(
                "provider subprocess returned invalid JSON"
            ) from exc
        if not isinstance(output, Mapping):
            raise ProviderExecutionError("provider subprocess output is not an object")
        return output

    def build_and_validate(
        self, arguments: Mapping[str, Any]
    ) -> tuple[Mapping[str, Any], Mapping[str, Any]]:
        output = self._execute(
            {"action": "build_and_validate", "arguments": dict(arguments)}
        )
        report = output.get("report")
        validation = output.get("validation")
        if not isinstance(report, Mapping) or not isinstance(validation, Mapping):
            raise ProviderExecutionError("provider build output is incomplete")
        self._validated_reports[canonical_json_sha256(report)] = validation
        return report, validation

    def build_and_validate_batch(
        self, arguments_list: Sequence[Mapping[str, Any]]
    ) -> list[tuple[Mapping[str, Any], Mapping[str, Any]]]:
        """Execute a batch of formal metric requests in one isolated python -I subprocess."""

        items = [dict(arguments) for arguments in arguments_list]
        if not items:
            return []
        output = self._execute(
            {"action": "build_and_validate_batch", "arguments_list": items}
        )
        raw_results = output.get("results")
        if not isinstance(raw_results, list) or len(raw_results) != len(items):
            raise ProviderExecutionError("provider batch output is incomplete")
        parsed: list[tuple[Mapping[str, Any], Mapping[str, Any]]] = []
        for entry in raw_results:
            if not isinstance(entry, Mapping):
                raise ProviderExecutionError("provider batch entry is not an object")
            report = entry.get("report")
            validation = entry.get("validation")
            if not isinstance(report, Mapping) or not isinstance(
                validation, Mapping
            ):
                raise ProviderExecutionError("provider batch entry is incomplete")
            self._validated_reports[canonical_json_sha256(report)] = validation
            parsed.append((report, validation))
        return parsed

    def validate_formal_report(
        self, report: Mapping[str, Any]
    ) -> Mapping[str, Any]:
        if self._verified_blobs is not None:
            try:
                report_sha256 = canonical_json_sha256(report)
            except (TypeError, ValueError):
                report_sha256 = ""
            cached = self._validated_reports.get(report_sha256)
            if cached is not None:
                return cached
        output = self._execute({"action": "validate", "report": dict(report)})
        validation = output.get("validation")
        if not isinstance(validation, Mapping):
            raise ProviderExecutionError("provider validation output is incomplete")
        return validation


def validate_development_provider_bridge_contract(
    value: Any, *, repo_root: Path | None = None
) -> ProtocolValidationReport:
    issues: list[ProtocolIssue] = []
    if not isinstance(value, Mapping):
        return ProtocolValidationReport(
            (
                ProtocolIssue(
                    code="PROVIDER_BRIDGE_CONTRACT_TYPE",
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
                code="PROVIDER_BRIDGE_CONTRACT_ENCODING",
                path="$",
                message=f"must be canonical finite JSON: {exc}",
            )
        )
    if actual_sha256 != EXPECTED_BRIDGE_CANONICAL_SHA256:
        issues.append(
            ProtocolIssue(
                code="PROVIDER_BRIDGE_CONTRACT_MISMATCH",
                path="$",
                message=(
                    "must match the frozen B0.8 provider bridge contract; "
                    f"expected={EXPECTED_BRIDGE_CANONICAL_SHA256} "
                    f"actual={actual_sha256}"
                ),
            )
        )
    if repo_root is not None:
        root = repo_root.resolve()
        try:
            load_metric_adapter_contract(root)
            load_development_pilot_preregistration(root)
            load_development_harness_contract(root)
            bindings = value["bindings"]
        except (KeyError, OSError, TypeError, ValueError) as exc:
            issues.append(
                ProtocolIssue(
                    code="PROVIDER_BRIDGE_UPSTREAM_INVALID",
                    path="$",
                    message=f"cannot validate upstream contracts: {exc}",
                )
            )
        else:
            expected_bindings = {
                "metric_provider_adapter_contract": ADAPTER_RELATIVE_PATH,
                "pilot_preregistration": PILOT_RELATIVE_PATH,
                "harness_conformance_contract": HARNESS_RELATIVE_PATH,
            }
            if not isinstance(bindings, Mapping) or set(bindings) != set(
                expected_bindings
            ):
                issues.append(
                    ProtocolIssue(
                        code="PROVIDER_BRIDGE_BINDING_INVALID",
                        path="$.bindings",
                        message="must contain exactly the three frozen bindings",
                    )
                )
            else:
                for name, relative_path in expected_bindings.items():
                    binding = bindings[name]
                    expected = {
                        "path": relative_path.as_posix(),
                        "sha256": file_sha256(root / relative_path),
                    }
                    if not isinstance(binding, Mapping) or binding != expected:
                        issues.append(
                            ProtocolIssue(
                                code="PROVIDER_BRIDGE_BINDING_INVALID",
                                path=f"$.bindings.{name}",
                                message="must bind the exact live artifact bytes",
                            )
                        )
    return ProtocolValidationReport(tuple(issues))


def load_development_provider_bridge_contract(
    repo_root: Path,
) -> ProviderBridgeContract:
    root = repo_root.resolve()
    value = json.loads((root / BRIDGE_RELATIVE_PATH).read_text(encoding="utf-8"))
    report = validate_development_provider_bridge_contract(value, repo_root=root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ValueError(f"invalid B0.8 provider bridge contract: {rendered}")
    scope = value["sentinel_scope"]
    temporal = value["training_support"]
    return ProviderBridgeContract(
        contract_id=value["contract_id"],
        seed=scope["seed"],
        surface_steps=scope["surface_steps"],
        artifact_kind=scope["artifact_kind"],
        artifact_level=scope["artifact_level"],
        train_start=temporal["start_index"],
        train_end=temporal["end_index_exclusive"],
        execution_authority=value["authority"]["execution_authority"],
        evidence_class=value["evidence_policy"]["evidence_class"],
        scientific_claim_authority=value["evidence_policy"][
            "scientific_claim_authority"
        ],
    )


def _resolve_artifact(
    surface: DevelopmentSurface, contract: ProviderBridgeContract
) -> ObservationArtifact:
    if (
        surface.receipt.role != "development"
        or surface.receipt.seed != contract.seed
        or surface.receipt.steps != contract.surface_steps
    ):
        raise ProviderBridgeAuthorizationError(
            "B0.8 permits only the exact development seed and 96-step surface"
        )
    matches = tuple(
        artifact
        for artifact in surface.degradations
        if artifact.kind == contract.artifact_kind
        and artifact.level == contract.artifact_level
    )
    if len(matches) != 1:
        raise ProviderBridgeAuthorizationError(
            "exactly one frozen provider-bridge artifact must be present"
        )
    return matches[0]


def _euclidean(left: Sequence[float], right: Sequence[float]) -> float:
    if len(left) != len(right) or not left:
        raise ProviderBridgeAuthorizationError("distance coordinates are invalid")
    value = math.sqrt(
        math.fsum((a - b) * (a - b) for a, b in zip(left, right, strict=True))
    )
    if not math.isfinite(value):
        raise ProviderBridgeAuthorizationError("distance is nonfinite")
    return value


def _median(values: Sequence[float]) -> float:
    ordered = sorted(values)
    if not ordered:
        raise ProviderBridgeAuthorizationError("median support is empty")
    midpoint = len(ordered) // 2
    if len(ordered) % 2:
        return ordered[midpoint]
    return ordered[midpoint - 1] + (
        ordered[midpoint] - ordered[midpoint - 1]
    ) / 2.0


def _build_artifact_training_block_formal_request(
    surface: DevelopmentSurface,
    *,
    artifact: ObservationArtifact,
    train_start: int,
    train_end: int,
    namespace: str,
) -> FormalMetricRequest:
    """Build one formal request after the caller authorizes artifact scope."""

    if not namespace or namespace.strip() != namespace:
        raise ProviderBridgeAuthorizationError("provider namespace is invalid")
    states = surface.oracle.latent_system.states[
        train_start:train_end
    ]
    observations = artifact.observations[
        train_start:train_end
    ]
    if len(states) != 48 or len(observations) != 48:
        raise ProviderBridgeAuthorizationError(
            "formal provider requests require the exact 48-sample training block"
        )
    block_payload_sha256 = canonical_json_sha256(
        {
            "source_artifact_sha256": artifact.payload_sha256,
            "block_start": train_start,
            "block_end": train_end,
            "observations": observations,
        }
    )
    pair_ids: list[str] = []
    expected_distances: list[float] = []
    observed_distances: list[float] = []
    sign_flipped_distances: list[float] = []
    sign_flipped = tuple(
        tuple(-value if index == 0 else value for index, value in enumerate(row))
        for row in observations
    )
    for left in range(len(states)):
        for right in range(left + 1, len(states)):
            pair_ids.append(f"train_pair_{left:03d}_{right:03d}")
            expected_distances.append(_euclidean(states[left], states[right]))
            observed_distances.append(
                _euclidean(observations[left], observations[right])
            )
            sign_flipped_distances.append(
                _euclidean(sign_flipped[left], sign_flipped[right])
            )
    positive = tuple(value for value in expected_distances if value > 0.0)
    local_radius = _median(positive)
    support_suffix = block_payload_sha256
    topology_result = {
        "adapter_id": f"{namespace}-explicit-no-topology-claim-control",
        "preserved": False,
        "result_id": f"{namespace}-no-topology-claim-{support_suffix}",
        "meaning": "provider_conformance_placeholder_not_topology_evidence",
    }
    arguments: dict[str, Any] = {
        "expected_distances": expected_distances,
        "observed_distances": observed_distances,
        "evaluation_pair_ids": pair_ids,
        "evaluation_support_id": (
            f"{namespace}-training-block-{support_suffix}-all-unordered-pairs"
        ),
        "observer_frame": {
            "system": "b0_controlled_switching_linear_dynamical_system_v0",
            "state": "six_dimensional_synthetic_oracle_state",
            "projection": (
                f"{artifact.artifact_id}_training_block_[{train_start},{train_end})"
            ),
            "intrinsic_distance_metric": "euclidean",
            "intrinsic_distance_unit": "synthetic_state_unit",
            "frame_distance_metric": "euclidean",
            "frame_distance_unit": "synthetic_state_unit",
            "guidance_coordinate_frame": (
                f"{namespace}_declared_provider_conformance_control_2d"
            ),
        },
        "scale_policy": "commensurate_units",
        "scale_calibration_id": "commensurate_units_no_calibration",
        "calibration_pair_ids": [],
        "calibration_expected_distances": [],
        "calibration_observed_distances": [],
        "coverage_observed_support": float(artifact.operator.spatial_rank),
        "coverage_declared_support": float(surface.receipt.state_dimension),
        "coverage_method": "observer_rank_over_declared_state_dimension",
        "coverage_support_id": f"{namespace}-coverage-{support_suffix}",
        "stability_observed_distance_sets": [
            observed_distances,
            sign_flipped_distances,
        ],
        "stability_frame_ids": ["base", "first_coordinate_sign_flip"],
        "stability_manifest_id": f"{namespace}-stability-{support_suffix}",
        "topology_preserved": False,
        "topology_adapter_id": topology_result["adapter_id"],
        "topology_result_id": topology_result["result_id"],
        "topology_result_sha256": canonical_json_sha256(topology_result),
        "local_radius": local_radius,
        "guidance_vectors": [[1.0, 0.0], [1.0, 0.0]],
        "guidance_source_ids": [
            "declared_reference_direction",
            "identity_control_direction",
        ],
        "guidance_manifest_id": f"{namespace}-guidance-control-{support_suffix}",
        "guidance_orientation_rule": (
            "fixed_identical_unit_vectors_for_provider_conformance_only"
        ),
    }
    return FormalMetricRequest(
        source_seed=surface.receipt.seed,
        source_generation_payload_sha256=surface.receipt.payload_sha256,
        observer_artifact_id=artifact.artifact_id,
        observer_artifact_sha256=artifact.payload_sha256,
        training_block_payload_sha256=block_payload_sha256,
        pair_count=len(pair_ids),
        local_radius=local_radius,
        provider_arguments=arguments,
    )


def build_training_block_formal_request(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
) -> FormalMetricRequest:
    """Build the exact B0.8 ephemeral provider request."""

    root = repo_root.resolve()
    contract = load_development_provider_bridge_contract(root)
    surface_report = validate_development_surface(surface, repo_root=root)
    if not surface_report.valid:
        rendered = "; ".join(issue.render() for issue in surface_report.issues)
        raise ProviderBridgeAuthorizationError(
            f"invalid B0.2 surface: {rendered}"
        )
    artifact = _resolve_artifact(surface, contract)
    return _build_artifact_training_block_formal_request(
        surface,
        artifact=artifact,
        train_start=contract.train_start,
        train_end=contract.train_end,
        namespace="b0.8",
    )


def _adapt_formal_metric_output(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
    request: FormalMetricRequest,
    provider: PinnedNeuralGeometryProvider,
    formal_report: Mapping[str, Any],
    validation: Mapping[str, Any],
) -> tuple[Mapping[str, Any], Mapping[str, Any], MetricAdapterResult]:
    """Verify and adapt one already-executed exact provider response."""

    if validation.get("valid") is not True or validation.get("errors") != []:
        raise ProviderExecutionError(
            "provider rejected its exact-revision formal report"
        )
    calculation_inputs = formal_report.get("calculation_inputs")
    if not isinstance(calculation_inputs, Mapping):
        raise ProviderExecutionError("provider report lacks calculation inputs")
    expected_inputs = {
        key: value
        for key, value in request.provider_arguments.items()
        if key != "observer_frame"
    }
    if canonical_json_sha256(dict(calculation_inputs)) != (
        canonical_json_sha256(expected_inputs)
    ) or formal_report.get("observer_frame") != request.provider_arguments[
        "observer_frame"
    ]:
        raise ProviderExecutionError(
            "provider report does not bind the exact authorized request"
        )
    if calculation_inputs.get("evaluation_support_id") != (
        request.provider_arguments["evaluation_support_id"]
    ):
        raise ProviderExecutionError("provider report training support mismatch")
    if formal_report.get("calculation_input_sha256") != canonical_json_sha256(
        {
            "observer_frame": request.provider_arguments["observer_frame"],
            "calculation_inputs": dict(calculation_inputs),
        }
    ):
        raise ProviderExecutionError(
            "provider calculation-input binding mismatch"
        )
    formal_report_sha256 = canonical_json_sha256(formal_report)
    adapter_result = adapt_validated_formal_metrics(
        repo_root.resolve(),
        source_receipt=surface.receipt,
        report_binding=MetricReportBinding(
            source_seed=request.source_seed,
            source_generation_payload_sha256=(
                request.source_generation_payload_sha256
            ),
            observer_artifact_id=request.observer_artifact_id,
            formal_report_sha256=formal_report_sha256,
        ),
        provider=provider,
        formal_report=formal_report,
    )
    if (
        adapter_result.status
        is not AdapterStatus.PARTIAL_WITH_REQUIRED_ABSTENTION
        or not adapter_result.provider_conformant
    ):
        raise ProviderExecutionError("B0.3 adapter rejected provider report")
    return formal_report, validation, adapter_result


def _execute_formal_metric_request(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
    request: FormalMetricRequest,
    provider: PinnedNeuralGeometryProvider,
) -> tuple[Mapping[str, Any], Mapping[str, Any], MetricAdapterResult]:
    """Execute and adapt one caller-authorized exact provider request."""

    formal_report, validation = provider.build_and_validate(
        request.provider_arguments
    )
    return _adapt_formal_metric_output(
        repo_root,
        surface=surface,
        request=request,
        provider=provider,
        formal_report=formal_report,
        validation=validation,
    )


def run_development_provider_bridge_sentinel(
    repo_root: Path,
    *,
    surface: DevelopmentSurface,
    provider_repository: Path,
) -> ProviderBridgeResult:
    """Execute one exact-revision provider bridge sentinel in memory."""

    root = repo_root.resolve()
    contract = load_development_provider_bridge_contract(root)
    request = build_training_block_formal_request(root, surface=surface)
    provider_identity = load_metric_adapter_contract(root).provider
    provider = PinnedNeuralGeometryProvider(
        provider_repository, provider_identity
    )
    contract_sha256 = file_sha256(root / BRIDGE_RELATIVE_PATH)
    try:
        formal_report, validation, adapter_result = _execute_formal_metric_request(
            root,
            surface=surface,
            request=request,
            provider=provider,
        )
        validation_sha256 = canonical_json_sha256(validation)
        formal_report_sha256 = canonical_json_sha256(formal_report)
    except (OSError, TypeError, ValueError, ProviderExecutionError) as exc:
        return ProviderBridgeResult(
            schema_version="b0.development_provider_bridge_result.v0.1",
            contract_id=contract.contract_id,
            contract_sha256=contract_sha256,
            status=ProviderBridgeStatus.ABSTAIN_PROVIDER_BRIDGE_INVALID,
            source_seed=request.source_seed,
            source_generation_payload_sha256=(
                request.source_generation_payload_sha256
            ),
            observer_artifact_id=request.observer_artifact_id,
            observer_artifact_sha256=request.observer_artifact_sha256,
            training_block_payload_sha256=(
                request.training_block_payload_sha256
            ),
            pair_count=request.pair_count,
            local_radius=request.local_radius,
            provider_identity=provider_identity,
            provider_verified=False,
            formal_report_sha256=None,
            provider_validation_sha256=None,
            adapted_result=None,
            issues=(f"PROVIDER_BRIDGE_{type(exc).__name__}",),
            raw_observations_embedded=False,
            latent_states_embedded=False,
            calculation_inputs_embedded=False,
            formal_report_embedded=False,
            evidence_class=contract.evidence_class,
            scientific_claim_authority=contract.scientific_claim_authority,
        )
    return ProviderBridgeResult(
        schema_version="b0.development_provider_bridge_result.v0.1",
        contract_id=contract.contract_id,
        contract_sha256=contract_sha256,
        status=ProviderBridgeStatus.MEASURED_PROVIDER_BRIDGE_CONFORMANCE,
        source_seed=request.source_seed,
        source_generation_payload_sha256=(
            request.source_generation_payload_sha256
        ),
        observer_artifact_id=request.observer_artifact_id,
        observer_artifact_sha256=request.observer_artifact_sha256,
        training_block_payload_sha256=request.training_block_payload_sha256,
        pair_count=request.pair_count,
        local_radius=request.local_radius,
        provider_identity=provider_identity,
        provider_verified=True,
        formal_report_sha256=formal_report_sha256,
        provider_validation_sha256=validation_sha256,
        adapted_result=adapter_result,
        issues=("DISTINGUISHABILITY_COLLAPSE_RATE_REMAINS_B0.4_ONLY",),
        raw_observations_embedded=False,
        latent_states_embedded=False,
        calculation_inputs_embedded=False,
        formal_report_embedded=False,
        evidence_class=contract.evidence_class,
        scientific_claim_authority=contract.scientific_claim_authority,
    )
