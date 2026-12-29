#!/usr/bin/env python3
"""Validate the Neural Observatory bootstrap without third-party dependencies."""

from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys


REQUIRED_REMOTE = "git@github.com:InvariantDynamics/neural-observatory-mitnc.git"
ACCEPTED_REMOTES = frozenset(
    {
        REQUIRED_REMOTE,
        "https://github.com/InvariantDynamics/neural-observatory-mitnc.git",
        "https://github.com/InvariantDynamics/neural-observatory-mitnc",
    }
)


def main() -> int:
    repo_root = Path(__file__).resolve().parents[1]
    sys.path.insert(0, str(repo_root / "src"))
    from neural_observatory.execution import (
        EXECUTION_RELATIVE_PATH,
        validate_development_execution_contract,
    )
    from neural_observatory.baselines import (
        BASELINE_RELATIVE_PATH,
        validate_development_baseline_contract,
    )
    from neural_observatory.distinguishability import (
        COLLAPSE_RELATIVE_PATH,
        validate_distinguishability_collapse_contract,
    )
    from neural_observatory.metrics import (
        ADAPTER_RELATIVE_PATH,
        validate_metric_adapter_contract,
    )
    from neural_observatory.pilot import (
        PILOT_RELATIVE_PATH,
        validate_development_pilot_preregistration,
    )
    from neural_observatory.harness import (
        HARNESS_RELATIVE_PATH,
        validate_development_harness_contract,
    )
    from neural_observatory.provider_bridge import (
        BRIDGE_RELATIVE_PATH,
        validate_development_provider_bridge_contract,
    )
    from neural_observatory.bundle import (
        BUNDLE_RELATIVE_PATH,
        validate_development_measurement_bundle_contract,
    )
    from neural_observatory.matrix import (
        MATRIX_RELATIVE_PATH,
        validate_development_degradation_matrix_contract,
    )
    from neural_observatory.folds import (
        FOLD_RELATIVE_PATH,
        validate_development_seed_fold_contract,
    )
    from neural_observatory.operators import (
        NUMERIC_OPERATOR_RELATIVE_PATH,
        validate_development_numeric_operator_contract,
    )
    from neural_observatory.execution_plan import (
        PILOT_EXECUTION_PLAN_RELATIVE_PATH,
        validate_development_pilot_execution_plan,
    )
    from neural_observatory.permutation_control import (
        PERMUTATION_AMENDMENT_RELATIVE_PATH,
        validate_development_permutation_amendment_contract,
    )
    from neural_observatory.result_package import (
        RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH,
        validate_development_result_package_contract,
    )
    from neural_observatory.multi_seed_runner import (
        MULTI_SEED_RUNNER_RELATIVE_PATH,
        validate_development_multi_seed_runner_contract,
    )
    from neural_observatory.preflight import (
        PREFLIGHT_RELATIVE_PATH,
        validate_development_runtime_preflight_contract,
    )
    from neural_observatory.activation import (
        ACTIVATION_CONFORMANCE_RELATIVE_PATH,
        validate_development_activation_conformance_contract,
    )
    from neural_observatory.run_bound_preflight import (
        RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH,
        validate_development_run_bound_preflight_conformance_contract,
    )
    from neural_observatory.authenticated_activation import (
        AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH,
        validate_development_authenticated_decision_conformance_contract,
    )
    from neural_observatory.activation_transaction import (
        ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH,
        validate_development_activation_transaction_contract,
    )
    from neural_observatory.operational_authorization import (
        OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH,
        validate_development_operational_authorization_design,
    )
    from neural_observatory.datasets import (
        DATASET_MANIFEST_RELATIVE_PATH,
        validate_bci_dataset_manifest,
        validate_bci_dataset_storage_binding,
    )
    from neural_observatory.mc_maze_small import (
        B0_22_SIGN_OFF_CHECKLIST_RELATIVE_PATH,
        validate_b0_22_sign_off_checklist,
    )
    from neural_observatory.provenance import validate_source_lock
    from neural_observatory.protocols import validate_b0_contract

    errors = list(
        validate_source_lock(
            repo_root, repo_root / "research" / "provenance" / "source-lock.json"
        )
    )
    b0_report = validate_b0_contract(repo_root)
    errors.extend(issue.render() for issue in b0_report.issues)
    try:
        dataset_manifest_value = json.loads(
            (repo_root / DATASET_MANIFEST_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.D1 dataset manifest cannot be loaded: {exc}")
    else:
        dataset_manifest_report = validate_bci_dataset_manifest(
            dataset_manifest_value
        )
        errors.extend(
            issue.render() for issue in dataset_manifest_report.issues
        )
        data_root_value = os.environ.get("NEURAL_OBSERVATORY_DATA_ROOT")
        if data_root_value:
            storage_report = validate_bci_dataset_storage_binding(
                dataset_manifest_value,
                repo_root=repo_root,
                data_root=Path(data_root_value),
            )
            errors.extend(issue.render() for issue in storage_report.issues)
    try:
        execution_value = json.loads(
            (repo_root / EXECUTION_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.2 execution contract cannot be loaded: {exc}")
    else:
        execution_report = validate_development_execution_contract(
            execution_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in execution_report.issues)
    try:
        adapter_value = json.loads(
            (repo_root / ADAPTER_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.3 metric adapter contract cannot be loaded: {exc}")
    else:
        adapter_report = validate_metric_adapter_contract(
            adapter_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in adapter_report.issues)
    try:
        collapse_value = json.loads(
            (repo_root / COLLAPSE_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.4 collapse contract cannot be loaded: {exc}")
    else:
        collapse_report = validate_distinguishability_collapse_contract(
            collapse_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in collapse_report.issues)
    try:
        baseline_value = json.loads(
            (repo_root / BASELINE_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.5 baseline contract cannot be loaded: {exc}")
    else:
        baseline_report = validate_development_baseline_contract(
            baseline_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in baseline_report.issues)
    try:
        pilot_value = json.loads(
            (repo_root / PILOT_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.6 pilot preregistration cannot be loaded: {exc}")
    else:
        pilot_report = validate_development_pilot_preregistration(
            pilot_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in pilot_report.issues)
    try:
        harness_value = json.loads(
            (repo_root / HARNESS_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.7 harness contract cannot be loaded: {exc}")
    else:
        harness_report = validate_development_harness_contract(
            harness_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in harness_report.issues)
    try:
        bridge_value = json.loads(
            (repo_root / BRIDGE_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.8 provider bridge contract cannot be loaded: {exc}")
    else:
        bridge_report = validate_development_provider_bridge_contract(
            bridge_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in bridge_report.issues)
    try:
        bundle_value = json.loads(
            (repo_root / BUNDLE_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.9 measurement bundle contract cannot be loaded: {exc}")
    else:
        bundle_report = validate_development_measurement_bundle_contract(
            bundle_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in bundle_report.issues)
    try:
        matrix_value = json.loads(
            (repo_root / MATRIX_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.10 degradation matrix contract cannot be loaded: {exc}")
    else:
        matrix_report = validate_development_degradation_matrix_contract(
            matrix_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in matrix_report.issues)
    try:
        fold_value = json.loads(
            (repo_root / FOLD_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.11 seed-fold contract cannot be loaded: {exc}")
    else:
        fold_report = validate_development_seed_fold_contract(
            fold_value, repo_root=repo_root
        )
        errors.extend(issue.render() for issue in fold_report.issues)
    try:
        numeric_operator_value = json.loads(
            (repo_root / NUMERIC_OPERATOR_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(
            f"B0.12 numeric-operator contract cannot be loaded: {exc}"
        )
    else:
        numeric_operator_report = (
            validate_development_numeric_operator_contract(
                numeric_operator_value,
                repo_root=repo_root,
            )
        )
        errors.extend(
            issue.render() for issue in numeric_operator_report.issues
        )
    try:
        execution_plan_value = json.loads(
            (repo_root / PILOT_EXECUTION_PLAN_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(
            f"B0.13 pilot execution plan cannot be loaded: {exc}"
        )
    else:
        execution_plan_report = validate_development_pilot_execution_plan(
            execution_plan_value,
            repo_root=repo_root,
        )
        errors.extend(issue.render() for issue in execution_plan_report.issues)
    try:
        permutation_amendment_value = json.loads(
            (repo_root / PERMUTATION_AMENDMENT_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(
            f"B0.14 permutation-control amendment cannot be loaded: {exc}"
        )
    else:
        permutation_amendment_report = (
            validate_development_permutation_amendment_contract(
                permutation_amendment_value,
                repo_root=repo_root,
            )
        )
        errors.extend(
            issue.render() for issue in permutation_amendment_report.issues
        )
    try:
        result_package_value = json.loads(
            (repo_root / RESULT_PACKAGE_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(
            f"B0.15 result-package contract cannot be loaded: {exc}"
        )
    else:
        result_package_report = validate_development_result_package_contract(
            result_package_value,
            repo_root=repo_root,
        )
        errors.extend(
            issue.render() for issue in result_package_report.issues
        )
    try:
        multi_seed_runner_value = json.loads(
            (repo_root / MULTI_SEED_RUNNER_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(
            f"B0.16 multi-seed runner contract cannot be loaded: {exc}"
        )
    else:
        multi_seed_runner_report = (
            validate_development_multi_seed_runner_contract(
                multi_seed_runner_value,
                repo_root=repo_root,
            )
        )
        errors.extend(
            issue.render() for issue in multi_seed_runner_report.issues
        )
    try:
        preflight_value = json.loads(
            (repo_root / PREFLIGHT_RELATIVE_PATH).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.17 preflight contract cannot be loaded: {exc}")
    else:
        preflight_report = validate_development_runtime_preflight_contract(
            preflight_value,
            repo_root=repo_root,
        )
        errors.extend(issue.render() for issue in preflight_report.issues)
    try:
        activation_value = json.loads(
            (repo_root / ACTIVATION_CONFORMANCE_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.18 activation contract cannot be loaded: {exc}")
    else:
        activation_report = validate_development_activation_conformance_contract(
            activation_value,
            repo_root=repo_root,
        )
        errors.extend(issue.render() for issue in activation_report.issues)
    try:
        run_bound_value = json.loads(
            (
                repo_root / RUN_BOUND_PREFLIGHT_CONFORMANCE_RELATIVE_PATH
            ).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.19 run-bound contract cannot be loaded: {exc}")
    else:
        run_bound_report = (
            validate_development_run_bound_preflight_conformance_contract(
                run_bound_value,
                repo_root=repo_root,
            )
        )
        errors.extend(issue.render() for issue in run_bound_report.issues)
    try:
        authenticated_decision_value = json.loads(
            (
                repo_root / AUTHENTICATED_DECISION_CONFORMANCE_RELATIVE_PATH
            ).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.20 authenticated-decision contract cannot be loaded: {exc}")
    else:
        authenticated_decision_report = (
            validate_development_authenticated_decision_conformance_contract(
                authenticated_decision_value,
                repo_root=repo_root,
            )
        )
        errors.extend(
            issue.render() for issue in authenticated_decision_report.issues
        )
    try:
        activation_transaction_value = json.loads(
            (
                repo_root / ACTIVATION_TRANSACTION_CONFORMANCE_RELATIVE_PATH
            ).read_text(encoding="utf-8")
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(f"B0.21 activation-transaction contract cannot be loaded: {exc}")
    else:
        activation_transaction_report = (
            validate_development_activation_transaction_contract(
                activation_transaction_value,
                repo_root=repo_root,
            )
        )
        errors.extend(
            issue.render() for issue in activation_transaction_report.issues
        )
    try:
        operational_authorization_value = json.loads(
            (repo_root / OPERATIONAL_AUTHORIZATION_DESIGN_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(
            f"B0.22 operational-authorization design cannot be loaded: {exc}"
        )
    else:
        operational_authorization_report = (
            validate_development_operational_authorization_design(
                operational_authorization_value,
                repo_root=repo_root,
            )
        )
        errors.extend(
            issue.render() for issue in operational_authorization_report.issues
        )
    try:
        mc_maze_checklist_value = json.loads(
            (repo_root / B0_22_SIGN_OFF_CHECKLIST_RELATIVE_PATH).read_text(
                encoding="utf-8"
            )
        )
    except (OSError, json.JSONDecodeError) as exc:
        errors.append(
            f"B0.22 MC_Maze_Small sign-off checklist cannot be loaded: {exc}"
        )
    else:
        errors.extend(validate_b0_22_sign_off_checklist(mc_maze_checklist_value))

    required = (
        "README.md",
        "AGENTS.md",
        "docs/architecture/repository-boundary.md",
        "docs/data-governance.md",
        "docs/claims/b0-claim-ledger-v0.1.md",
        "docs/plans/b0-1-observer-surface-protocol-contract.md",
        "docs/plans/b0-3-metric-provider-adapter-contract.md",
        "docs/plans/b0-4-distinguishability-collapse-contract.md",
        "docs/plans/b0-5-development-measurement-baselines.md",
        "docs/plans/b0-6-development-pilot-preregistration.md",
        "docs/plans/b0-7-development-harness-conformance.md",
        "docs/plans/b0-8-development-provider-bridge-conformance.md",
        "docs/plans/b0-9-development-measurement-bundle-conformance.md",
        "docs/plans/b0-10-development-degradation-matrix-conformance.md",
        "docs/plans/b0-11-development-seed-fold-conformance.md",
        "docs/plans/b0-12-development-numeric-operator-conformance.md",
        "docs/plans/b0-13-development-pilot-execution-plan.md",
        "docs/plans/b0-14-development-permutation-control-amendment.md",
        "docs/plans/b0-15-development-result-package-conformance.md",
        "docs/plans/b0-16-development-multi-seed-runner-conformance.md",
        "docs/plans/b0-17-development-runtime-preflight-conformance.md",
        "docs/plans/b0-18-development-activation-receipt-conformance.md",
        "docs/plans/b0-19-development-run-bound-preflight-conformance.md",
        "docs/plans/b0-20-development-authenticated-activation-decision-conformance.md",
        "docs/plans/b0-21-development-activation-transaction-conformance.md",
        "docs/plans/b0-22-development-operational-authorization-workflow-design.md",
        "docs/plans/b0-22-mc-maze-small-ten-decision-sign-off-checklist.md",
        "docs/plans/b0-d1-public-dataset-intake.md",
        "docs/plans/next-slice.md",
        "protocols/README.md",
        "protocols/b0/observer-surface-protocol-v0.1.json",
        "protocols/b0/split-manifest-v0.1.json",
        "protocols/b0/development-execution-v0.1.json",
        "protocols/b0/metric-provider-adapter-v0.1.json",
        "protocols/b0/distinguishability-collapse-v0.1.json",
        "protocols/b0/development-measurement-baselines-v0.1.json",
        "protocols/b0/development-pilot-preregistration-v0.1.json",
        "protocols/b0/development-harness-conformance-v0.1.json",
        "protocols/b0/development-provider-bridge-v0.1.json",
        "protocols/b0/development-measurement-bundle-v0.1.json",
        "protocols/b0/development-degradation-matrix-v0.1.json",
        "protocols/b0/development-seed-fold-conformance-v0.1.json",
        "protocols/b0/development-numeric-operator-conformance-v0.1.json",
        "protocols/b0/development-pilot-execution-plan-v0.1.json",
        (
            "protocols/b0/"
            "development-pilot-permutation-amendment-v0.1.json"
        ),
        "protocols/b0/development-result-package-conformance-v0.1.json",
        (
            "protocols/b0/"
            "development-multi-seed-matrix-runner-conformance-v0.1.json"
        ),
        "protocols/b0/development-runtime-preflight-conformance-v0.1.json",
        (
            "protocols/b0/"
            "development-pilot-activation-receipt-conformance-v0.1.json"
        ),
        (
            "protocols/b0/"
            "development-run-bound-preflight-lifecycle-conformance-v0.1.json"
        ),
        (
            "protocols/b0/"
            "development-authenticated-activation-decision-conformance-v0.1.json"
        ),
        (
            "protocols/b0/"
            "development-activation-transaction-coordinator-conformance-v0.1.json"
        ),
        (
            "protocols/b0/"
            "development-operational-authorization-workflow-design-v0.1.json"
        ),
        "protocols/b0/b0-22-mc-maze-small-ten-decision-sign-off-checklist-v0.1.json",
        "protocols/b0/bci-dataset-manifest-v0.1.json",
        "protocols/schemas/observer-surface-protocol-v0.1.schema.json",
        "protocols/schemas/split-manifest-v0.1.schema.json",
        "protocols/schemas/development-execution-v0.1.schema.json",
        "protocols/schemas/generation-receipt-v0.1.schema.json",
        "protocols/schemas/metric-provider-adapter-v0.1.schema.json",
        "protocols/schemas/distinguishability-collapse-v0.1.schema.json",
        "protocols/schemas/development-measurement-baselines-v0.1.schema.json",
        "protocols/schemas/development-pilot-preregistration-v0.1.schema.json",
        "protocols/schemas/development-harness-conformance-v0.1.schema.json",
        "protocols/schemas/development-provider-bridge-v0.1.schema.json",
        "protocols/schemas/development-measurement-bundle-v0.1.schema.json",
        "protocols/schemas/development-degradation-matrix-v0.1.schema.json",
        "protocols/schemas/development-seed-fold-conformance-v0.1.schema.json",
        (
            "protocols/schemas/"
            "development-numeric-operator-conformance-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-pilot-execution-plan-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-pilot-permutation-amendment-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-result-package-conformance-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-pilot-result-package-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-multi-seed-matrix-runner-conformance-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-runtime-preflight-conformance-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-runtime-preflight-receipt-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-pilot-activation-receipt-conformance-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-pilot-activation-request-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-pilot-activation-decision-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-run-bound-preflight-lifecycle-conformance-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-run-bound-preflight-receipt-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-run-bound-preflight-lifecycle-event-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-authenticated-activation-decision-conformance-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-authenticated-activation-decision-envelope-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-authenticated-activation-decision-lifecycle-event-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-activation-transaction-coordinator-conformance-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-activation-transaction-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-activation-transaction-event-v0.1.schema.json"
        ),
        (
            "protocols/schemas/"
            "development-operational-authorization-workflow-design-v0.1."
            "schema.json"
        ),
        (
            "protocols/schemas/"
            "development-operational-authorization-decision-v0.1.schema.json"
        ),
        "protocols/schemas/bci-dataset-manifest-v0.1.schema.json",
        "research/bci/from-neural-shadows-to-trusted-control-bci-theory-and-research-program-v0.2.md",
        "research/bci/bci-theory-reconciliation-and-major-deviations-v0.2.md",
    )
    for relative in required:
        if not (repo_root / relative).is_file():
            errors.append(f"required file is missing: {relative}")

    git_env = os.environ.copy()
    git_env.update({"LC_ALL": "C", "LANG": "C"})
    try:
        branch = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=repo_root,
            env=git_env,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if branch != "main":
            errors.append(f"expected branch main, found {branch!r}")
        remote = subprocess.run(
            ["git", "remote", "get-url", "origin"],
            cwd=repo_root,
            env=git_env,
            check=True,
            capture_output=True,
            text=True,
        ).stdout.strip()
        if remote not in ACCEPTED_REMOTES:
            errors.append(f"unexpected origin: {remote!r}")
    except (OSError, subprocess.CalledProcessError) as exc:
        errors.append(f"git repository validation failed: {exc}")

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("neural-observatory repository contract: valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
