"""Fail-closed command line for B0 validation and bounded development tools."""

from __future__ import annotations

import argparse
from collections.abc import Sequence
import json
import os
from pathlib import Path
import sys
from typing import Any

from .execution import (
    EXECUTION_RELATIVE_PATH,
    ExecutionAuthorizationError,
    validate_development_execution_contract,
)
from .baselines import (
    BASELINE_RELATIVE_PATH,
    validate_development_baseline_contract,
)
from .distinguishability import (
    COLLAPSE_RELATIVE_PATH,
    validate_distinguishability_collapse_contract,
)
from .metrics import (
    ADAPTER_RELATIVE_PATH,
    validate_metric_adapter_contract,
)
from .pilot import (
    PILOT_RELATIVE_PATH,
    validate_development_pilot_preregistration,
)
from .harness import (
    HARNESS_RELATIVE_PATH,
    validate_development_harness_contract,
)
from .provider_bridge import (
    BRIDGE_RELATIVE_PATH,
    validate_development_provider_bridge_contract,
)
from .bundle import (
    BUNDLE_RELATIVE_PATH,
    validate_development_measurement_bundle_contract,
)
from .matrix import (
    MATRIX_RELATIVE_PATH,
    validate_development_degradation_matrix_contract,
)
from .folds import (
    FOLD_RELATIVE_PATH,
    validate_development_seed_fold_contract,
)
from .operators import (
    NUMERIC_OPERATOR_RELATIVE_PATH,
    validate_development_numeric_operator_contract,
)
from .execution_plan import (
    PILOT_EXECUTION_PLAN_RELATIVE_PATH,
    validate_development_pilot_execution_plan,
)
from .permutation_control import (
    PERMUTATION_AMENDMENT_RELATIVE_PATH,
    validate_development_permutation_amendment_contract,
)
from .result_package import (
    RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
    validate_development_result_package_contract,
)
from .multi_seed_runner import (
    MULTI_SEED_RUNNER_RELATIVE_PATH,
    validate_development_multi_seed_runner_contract,
)
from .preflight import (
    PREFLIGHT_RELATIVE_PATH,
    collect_development_runtime_preflight,
    validate_development_runtime_preflight_contract,
)
from .activation import (
    ACTIVATION_CONFORMANCE_RELATIVE_PATH,
    validate_development_activation_conformance_contract,
)
from .run_bound_preflight import (
    RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH,
    validate_development_run_bound_preflight_conformance_contract,
)
from .authenticated_activation import (
    AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH,
    validate_development_authenticated_decision_conformance_contract,
)
from .activation_transaction import (
    ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH,
    validate_development_activation_transaction_contract,
)
from .operational_authorization import (
    OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH,
    assess_development_operational_authorization_readiness,
    validate_development_operational_authorization_design,
)
from .datasets import (
    DATASET_MANIFEST_RELATIVE_PATH,
    validate_bci_dataset_manifest,
    validate_bci_dataset_storage_binding,
)
from .dev_pilot_v02 import (
    V02_DEFAULT_STEPS,
    DevelopmentPilotV02Error,
    run_development_pilot_v02,
)
from .mc_maze_small import (
    McMazeSmallFirewallError,
    probe_mc_maze_small_readiness,
)
from .provenance import validate_source_lock
from .protocols import validate_b0_contract
from .synthetic import (
    generate_development_surface,
    validate_generation_receipt,
    write_generation_receipt,
)


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"{path} must contain a JSON object")
    return value


def _repository_errors(repo_root: Path) -> tuple[str, ...]:
    lock_path = repo_root / "research" / "provenance" / "source-lock.json"
    errors = list(validate_source_lock(repo_root, lock_path))
    b0_report = validate_b0_contract(repo_root)
    errors.extend(issue.render() for issue in b0_report.issues)
    dataset_manifest_value = _load_json(
        repo_root / DATASET_MANIFEST_RELATIVE_PATH
    )
    dataset_manifest_report = validate_bci_dataset_manifest(
        dataset_manifest_value
    )
    errors.extend(issue.render() for issue in dataset_manifest_report.issues)
    data_root_value = os.environ.get("NEURAL_OBSERVATORY_DATA_ROOT")
    if data_root_value:
        storage_report = validate_bci_dataset_storage_binding(
            dataset_manifest_value,
            repo_root=repo_root,
            data_root=Path(data_root_value),
        )
        errors.extend(issue.render() for issue in storage_report.issues)
    execution_report = validate_development_execution_contract(
        _load_json(repo_root / EXECUTION_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in execution_report.issues)
    adapter_report = validate_metric_adapter_contract(
        _load_json(repo_root / ADAPTER_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in adapter_report.issues)
    collapse_report = validate_distinguishability_collapse_contract(
        _load_json(repo_root / COLLAPSE_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in collapse_report.issues)
    baseline_report = validate_development_baseline_contract(
        _load_json(repo_root / BASELINE_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in baseline_report.issues)
    pilot_report = validate_development_pilot_preregistration(
        _load_json(repo_root / PILOT_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in pilot_report.issues)
    harness_report = validate_development_harness_contract(
        _load_json(repo_root / HARNESS_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in harness_report.issues)
    bridge_report = validate_development_provider_bridge_contract(
        _load_json(repo_root / BRIDGE_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in bridge_report.issues)
    bundle_report = validate_development_measurement_bundle_contract(
        _load_json(repo_root / BUNDLE_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in bundle_report.issues)
    matrix_report = validate_development_degradation_matrix_contract(
        _load_json(repo_root / MATRIX_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in matrix_report.issues)
    fold_report = validate_development_seed_fold_contract(
        _load_json(repo_root / FOLD_RELATIVE_PATH), repo_root=repo_root
    )
    errors.extend(issue.render() for issue in fold_report.issues)
    numeric_operator_report = validate_development_numeric_operator_contract(
        _load_json(repo_root / NUMERIC_OPERATOR_RELATIVE_PATH),
        repo_root=repo_root,
    )
    errors.extend(issue.render() for issue in numeric_operator_report.issues)
    execution_plan_report = validate_development_pilot_execution_plan(
        _load_json(repo_root / PILOT_EXECUTION_PLAN_RELATIVE_PATH),
        repo_root=repo_root,
    )
    errors.extend(issue.render() for issue in execution_plan_report.issues)
    permutation_amendment_report = (
        validate_development_permutation_amendment_contract(
            _load_json(repo_root / PERMUTATION_AMENDMENT_RELATIVE_PATH),
            repo_root=repo_root,
        )
    )
    errors.extend(
        issue.render() for issue in permutation_amendment_report.issues
    )
    result_package_report = validate_development_result_package_contract(
        _load_json(repo_root / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH),
        repo_root=repo_root,
    )
    errors.extend(issue.render() for issue in result_package_report.issues)
    multi_seed_runner_report = validate_development_multi_seed_runner_contract(
        _load_json(repo_root / MULTI_SEED_RUNNER_RELATIVE_PATH),
        repo_root=repo_root,
    )
    errors.extend(issue.render() for issue in multi_seed_runner_report.issues)
    preflight_report = validate_development_runtime_preflight_contract(
        _load_json(repo_root / PREFLIGHT_RELATIVE_PATH),
        repo_root=repo_root,
    )
    errors.extend(issue.render() for issue in preflight_report.issues)
    activation_report = validate_development_activation_conformance_contract(
        _load_json(repo_root / ACTIVATION_CONFORMANCE_RELATIVE_PATH),
        repo_root=repo_root,
    )
    errors.extend(issue.render() for issue in activation_report.issues)
    run_bound_report = (
        validate_development_run_bound_preflight_conformance_contract(
            _load_json(repo_root / RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH),
            repo_root=repo_root,
        )
    )
    errors.extend(issue.render() for issue in run_bound_report.issues)
    authenticated_decision_report = (
        validate_development_authenticated_decision_conformance_contract(
            _load_json(
                repo_root / AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH
            ),
            repo_root=repo_root,
        )
    )
    errors.extend(
        issue.render() for issue in authenticated_decision_report.issues
    )
    activation_transaction_report = (
        validate_development_activation_transaction_contract(
            _load_json(
                repo_root / ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH
            ),
            repo_root=repo_root,
        )
    )
    errors.extend(
        issue.render() for issue in activation_transaction_report.issues
    )
    operational_authorization_report = (
        validate_development_operational_authorization_design(
            _load_json(repo_root / OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH),
            repo_root=repo_root,
        )
    )
    errors.extend(
        issue.render() for issue in operational_authorization_report.issues
    )
    return tuple(errors)


def _run_validate(repo_root: Path) -> int:
    errors = _repository_errors(repo_root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("source-lock: valid")
    print("b0.1 observer-surface contract: valid")
    print("b0.2 development execution contract: valid")
    print("b0.3 metric provider adapter contract: valid")
    print("b0.4 distinguishability-collapse metric contract: valid")
    print("b0.5 development measurement baseline contract: valid")
    print("b0.6 development pilot preregistration: valid")
    print("b0.7 single-artifact harness conformance contract: valid")
    print("b0.8 training-block provider bridge contract: valid")
    print("b0.9 single-artifact measurement bundle contract: valid")
    print("b0.10 single-seed degradation matrix contract: valid")
    print("b0.11 two-seed fold-manifest conformance contract: valid")
    print("b0.12 fixture numeric-operator conformance contract: valid")
    print("b0.13 complete-development execution plan contract: valid")
    print("b0.14 fold-local permutation-control amendment: valid")
    print("b0.15 aggregate result-package writer conformance: valid")
    print("b0.16 bounded multi-seed matrix-runner conformance: valid")
    print("b0.17 read-only runtime preflight conformance: valid")
    print("b0.18 prospective activation receipt conformance: valid")
    print("b0.19 invented run-bound preflight lifecycle conformance: valid")
    print("b0.20 invented authenticated decision persistence conformance: valid")
    print("b0.21 invented activation transaction coordinator conformance: valid")
    print("b0.22 operational authorization workflow design: valid")
    print("b0.d1 bci dataset manifest contract: valid")
    return 0


def _run_generate_development(
    repo_root: Path,
    *,
    seed: int,
    steps: int | None,
    receipt_path: Path | None,
) -> int:
    surface = generate_development_surface(
        repo_root,
        seed=seed,
        steps=steps,
    )
    report = validate_generation_receipt(surface.receipt, repo_root=repo_root)
    if not report.valid:
        rendered = "; ".join(issue.render() for issue in report.issues)
        raise ExecutionAuthorizationError(
            f"generated receipt failed live validation: {rendered}"
        )
    if receipt_path is not None:
        write_generation_receipt(
            surface.receipt,
            receipt_path,
            repo_root=repo_root,
        )
    print(json.dumps(surface.receipt.as_mapping(), indent=2, sort_keys=True))
    return 0


def _run_preflight_development(
    repo_root: Path,
    *,
    provider_repository: Path,
    output_root: Path,
) -> int:
    receipt = collect_development_runtime_preflight(
        repo_root,
        provider_repository=provider_repository,
        output_root=output_root,
    )
    print(json.dumps(receipt.as_mapping(), indent=2, sort_keys=True))
    return 0


def _run_operational_authorization_readiness(repo_root: Path) -> int:
    readiness = assess_development_operational_authorization_readiness(repo_root)
    print(json.dumps(readiness.as_mapping(), indent=2, sort_keys=True))
    return 0


def _run_dev_pilot_v02(
    repo_root: Path,
    *,
    output_dir: Path,
    provider_repository: Path | None,
    steps: int,
    seeds: Sequence[int] | None,
) -> int:
    readout = run_development_pilot_v02(
        repo_root,
        output_dir=output_dir,
        provider_repository=provider_repository,
        seeds=seeds,
        steps=steps,
    )
    summary = {
        "schema_version": readout["schema_version"],
        "boundary": readout["boundary"],
        "scientific_claim_authority": readout["scientific_claim_authority"],
        "seed_count": readout["seed_count"],
        "total_records": readout["total_records"],
        "elapsed_seconds": readout["elapsed_seconds"],
        "output_path": str((output_dir.resolve() / "dev-pilot-v02-readout.json")),
        "control_diagnostics": readout["control_diagnostics"],
        "loso_summary": [
            {
                "metric_id": item["metric_id"],
                "decoder_family": item["decoder_family"],
                "macro_mean_m0_mse": item.get("macro_mean_m0_mse"),
                "macro_mean_m1_mse": item.get("macro_mean_m1_mse"),
                "macro_mean_delta_mse": item.get("macro_mean_delta_mse"),
                "relative_mse_reduction_pct": item.get(
                    "relative_mse_reduction_pct"
                ),
                "positive_delta_seed_count": item.get(
                    "positive_delta_seed_count"
                ),
                "macro_mean_permuted_delta_mse": item.get(
                    "macro_mean_permuted_delta_mse"
                ),
            }
            for item in readout["loso_meta_model_results"]
        ],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0


def _run_probe_mc_maze_small(
    repo_root: Path,
    *,
    data_root: Path | None,
) -> int:
    report = probe_mc_maze_small_readiness(
        repo_root,
        data_root=data_root,
        verify_hdf5_header=True,
    )
    print(json.dumps(report.as_mapping(), indent=2, sort_keys=True))
    return 0


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="neural-observatory",
        description=(
            "Validate Neural Observatory B0 contracts or generate a "
            "digest-only B0.2 development receipt."
        ),
    )
    subparsers = parser.add_subparsers(dest="command")
    subparsers.add_parser(
        "validate",
        help="validate repository and B0.1 through B0.22 contracts",
    )
    subparsers.add_parser(
        "operational-authorization-readiness",
        help="emit deterministic non-authorizing B0.22 readiness JSON",
    )
    generate = subparsers.add_parser(
        "generate-development",
        help="generate one authorized development surface in memory",
    )
    generate.add_argument(
        "--seed",
        required=True,
        type=int,
        help="seed listed in the frozen development partition",
    )
    generate.add_argument(
        "--steps",
        type=int,
        help="trajectory length within the frozen B0.2 bounds",
    )
    generate.add_argument(
        "--receipt",
        type=Path,
        help="optional .json receipt path outside the repository",
    )
    preflight = subparsers.add_parser(
        "preflight-development",
        help="emit one ephemeral non-run-bound B0.17 read-only receipt",
    )
    preflight.add_argument(
        "--provider-repository",
        required=True,
        type=Path,
        help="existing sibling repository containing the pinned provider",
    )
    preflight.add_argument(
        "--output-root",
        required=True,
        type=Path,
        help="existing external directory to inspect without writing",
    )
    dev_pilot = subparsers.add_parser(
        "run-dev-pilot-v02",
        help=(
            "run the repaired unprivileged 12-seed v0.2 synthetic development "
            "pilot (DEVELOPMENT_ONLY_NOT_CONFIRMATORY; writes outside Git)"
        ),
    )
    dev_pilot.add_argument(
        "--output-dir",
        required=True,
        type=Path,
        help="outside-Git output directory for dev-pilot-v02-readout.json",
    )
    dev_pilot.add_argument(
        "--provider-repository",
        type=Path,
        default=None,
        help="optional sibling neural-geometry repository path",
    )
    dev_pilot.add_argument(
        "--steps",
        type=int,
        default=V02_DEFAULT_STEPS,
        help=f"trajectory length >= 96 (default: {V02_DEFAULT_STEPS})",
    )
    dev_pilot.add_argument(
        "--seeds",
        type=int,
        nargs="+",
        default=None,
        help="optional subset of frozen development seeds (1101..1112)",
    )
    mc_probe = subparsers.add_parser(
        "probe-mc-maze-small",
        help="read-only metadata & HDF5 header readiness probe for MC_Maze_Small",
    )
    mc_probe.add_argument(
        "--data-root",
        type=Path,
        default=None,
        help="optional outside-Git public-candidates directory",
    )
    return parser


def main(
    argv: Sequence[str] | None = None,
    *,
    repo_root: Path | None = None,
) -> int:
    """Run the CLI; no arguments preserves the legacy validation behavior."""

    arguments = list(sys.argv[1:] if argv is None else argv)
    parser = _build_parser()
    namespace = parser.parse_args(arguments)
    command = namespace.command or "validate"
    root = (
        Path(__file__).resolve().parents[2]
        if repo_root is None
        else repo_root.resolve()
    )
    try:
        if command == "validate":
            return _run_validate(root)
        if command == "generate-development":
            return _run_generate_development(
                root,
                seed=namespace.seed,
                steps=namespace.steps,
                receipt_path=namespace.receipt,
            )
        if command == "preflight-development":
            return _run_preflight_development(
                root,
                provider_repository=namespace.provider_repository,
                output_root=namespace.output_root,
            )
        if command == "operational-authorization-readiness":
            return _run_operational_authorization_readiness(root)
        if command == "run-dev-pilot-v02":
            return _run_dev_pilot_v02(
                root,
                output_dir=namespace.output_dir,
                provider_repository=namespace.provider_repository,
                steps=namespace.steps,
                seeds=namespace.seeds,
            )
        if command == "probe-mc-maze-small":
            return _run_probe_mc_maze_small(
                root,
                data_root=namespace.data_root,
            )
    except (
        DevelopmentPilotV02Error,
        ExecutionAuthorizationError,
        McMazeSmallFirewallError,
        OSError,
        ValueError,
    ) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    parser.error(f"unsupported command: {command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
