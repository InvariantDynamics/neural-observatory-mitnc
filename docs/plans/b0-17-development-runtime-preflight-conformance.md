# B0.17 Development Runtime Preflight Conformance

**Status:** Frozen read-only runtime, provider, capacity, and output-root
preflight conformance; pilot gate closed

**Evidence class:** `E1_READ_ONLY_PREFLIGHT_CONFORMANCE_ONLY`

**Execution authority:**
`READ_ONLY_RUNTIME_PROVIDER_CAPACITY_OUTPUT_ROOT_PREFLIGHT_CONFORMANCE_ONLY`

**Scientific claim authority:** `NONE`

## Goal

Implement and falsify the read-only admission check required before a future
complete development-pilot run. The preflight binds the source repository,
runtime, exact pinned Neural Geometry provider, topology-derived capacity
guardrails, and a caller-supplied existing external output root without
generating data, executing the provider, or writing a receipt.

The slice answers:

> Can the current environment be inspected deterministically and fail closed
> against the frozen development topology while leaving the inspected output
> directory unchanged and withholding run authority?

It does not answer whether the complete pilot will execute successfully or
whether any structural metric predicts decoder loss.

## Boundary and non-goals

B0.17 binds the exact B0.13 execution plan, B0.15 result-package contract,
B0.16 multi-seed runner conformance contract, B0.8 provider bridge, B0.3
provider identity, and the closed preflight-receipt schema.

It may:

- read the Neural Observatory origin, branch, current `HEAD`, and working-tree
  status with Git optional locks disabled;
- read Python, operating-system, machine, CPU, and physical-memory metadata;
- verify the exact provider origin, revision, implementation bytes, protocol
  bytes, and canonical protocol digest through the existing B0.8 verifier;
- read metadata, effective permission access, filesystem identity, and free
  bytes for an existing external directory; and
- emit one in-memory or standard-output conformance receipt.

It does not:

- create or write the output root, retain the receipt, or perform a write probe;
- execute the provider build/validation path, either decoder, or a meta-model;
- generate a development surface or read any B0.10 feature/outcome value;
- run the 12-seed pilot, write a checkpoint/result, or consume a split;
- issue a clean-revision receipt, run-bound receipt, or execution authorization;
- benchmark runtime performance or guarantee that a future run will succeed;
- select thresholds, score a reserved split, or compute significance; or
- support B1, neuroscience, BCI-function, clinical, OFS, or cross-domain claims.

## Assumptions and inputs

- The caller supplies the Neural Observatory repository root, an existing
  provider Git repository, and an existing output directory outside the source
  repository.
- The source repository must retain the expected origin and `main` branch.
  A dirty working tree is observable during conformance but blocks a future
  run-bound receipt.
- The pinned provider revision must already exist in the supplied provider Git
  object database. Mutable provider working-tree code is never imported.
- The output directory may be inspected through read-only filesystem calls.
  Effective permission access is a precheck, not proof that a later atomic
  publication will succeed.
- CPython 3.11 or newer on Darwin or Linux is the frozen runtime surface.

## Dataset and split policy

No dataset or generated surface is opened. The frozen B0 seed manifest is read
only to confirm that development, calibration, primary, and replication
partitions remain unconsumed. B0.17 grants no development, calibration,
primary, or replication execution authority.

## Capacity model

The capacity calculation is an admission guardrail, not a benchmark. Its base
numerical-payload estimate is derived from the frozen B0 topology:

| Component | Frozen arithmetic | Bytes |
|---|---:|---:|
| Twelve canonical surfaces | `12 × 96 × (6 + 2 + 6) × 8` | 129,024 |
| Twenty-two observed artifacts per seed | `12 × 22 × 96 × 6 × 8` | 1,216,512 |
| Fold-row numeric upper bound | `14,976 × 8 × 8` | 958,464 |
| Base numerical payload | sum | 2,304,000 |

The contract applies a `256×` working-set headroom factor, producing a
589,824,000-byte peak estimate, and then requires four times that estimate in
physical memory: 2,359,296,000 bytes. It separately freezes a 67,108,864-byte
output-plus-temporary estimate and requires `16×` free-space headroom:
1,073,741,824 bytes.

These large factors bound Python objects, provider subprocess overhead,
intermediate matrices, JSON expansion, and atomic-publication temporary state
conservatively. They have not been empirically calibrated. Passing them is not
a performance or completion guarantee; failing them blocks the preflight.

## Baselines, controls, and falsifiers

The relevant baselines are identity and non-mutation, not model performance:

- source origin and branch must equal the frozen values;
- provider identity must match every B0.3/B0.8 revision and digest field;
- the output directory stat fingerprint must be identical before and after the
  preflight;
- no entry may appear in an initially empty output directory;
- the receipt must remain `run_bound=false`, `run_id=null`,
  `receipt_persisted=false`, and `execution_ready=false`; and
- every frozen split must remain unconsumed.

Negative controls cover a missing, file, symlink, and repository-local output
root; a non-provider directory; insufficient physical memory; insufficient
free space; authority/claim mutations; removed blockers; and upstream binding
drift. Invalid output targets are rejected without creation. Provider and
capacity failures return a nonauthorizing fail receipt. The semantic validator
also rejects a recomputed-digest receipt when its ordered 13-check roster is
replaced, a check status disagrees with its observed field, provider success
and error fields conflict, capacity booleans disagree with observed thresholds,
or derived run blockers are missing or spurious.

Atomic hard-link publication is deliberately recorded as
`NOT_PROBED_READ_ONLY`. B0.15 already owns the write-path conformance sentinel;
B0.17 does not duplicate it by writing a probe file.

## Receipt semantics

The closed receipt contains only aggregate environment metadata and digests:
source identity, runtime metadata, provider identity and verification status,
capacity estimates and observations, output-root metadata, ordered checks, and
remaining blockers. It embeds no raw observation, latent state, target,
feature, prediction, model parameter, provider report, or experimental result.
The receipt schema freezes all 13 check positions; Python validation additionally
reconciles nested fields, statuses, blocker derivation, exact provider identity,
capacity thresholds, and the external repository boundary.

`PREFLIGHT_CONFORMANCE_PASS_RUN_NOT_AUTHORIZED` means that no hard read-only
check failed. It does not mean the repository is clean, the receipt is bound to
a future run, output publication was proven, or pilot execution is authorized.

## Activation effect

B0.16 resolved `multi_seed_runner_not_implemented`. B0.17 resolves the broad
implementation blocker `runtime_capacity_not_preflighted` but replaces it with
the more precise `run_bound_preflight_receipt_not_issued` requirement.

Three blockers remain:

- `run_bound_preflight_receipt_not_issued`;
- `execution_authorization_not_granted`; and
- `result_retention_not_authorized`.

A later run-bound receipt must name the exact run ID, operator, time, external
output root, authorization digest, and clean source revision. B0.17 does not
define or issue that receipt.

## Validation

Run:

```shell
python3 -m unittest tests.test_development_runtime_preflight -v
python3 -m unittest tests.test_cli -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

For a live ephemeral inspection:

```shell
python3 -m neural_observatory.cli preflight-development \
  --provider-repository ../neural-geometry \
  --output-root /existing/external/directory
```

The command prints the receipt and offers no receipt-path option.

## Risks and interpretation

- Physical memory is total installed memory, not instantaneous available
  memory. The future authorization gate may require a stricter live check.
- `os.access` is only an effective-process permission precheck. The B0.15
  no-clobber writer remains the authority for actual publication behavior.
- Free bytes can change immediately after observation.
- The capacity estimate is topology-derived and deliberately conservative, not
  empirical runtime evidence.
- A dirty source tree can pass conformance but cannot bind a future run.
- A verified provider identity establishes exact-byte provenance, not metric
  validity.

## Stop condition and next gate

Stop when the contract and both schemas are frozen, live exact-provider
verification passes, output-root non-mutation is demonstrated, adversarial
controls fail closed, the CLI emits only an ephemeral non-run-bound receipt,
repository validation and the full test suite pass, and every split remains
unconsumed.

Do not create a run-bound receipt, retain a pilot result, or execute the pilot
under B0.17. B0.18 is the realized successor: it defines and tests separate
prospective activation request and decision shapes on invented fixtures only,
without issuing a run-bound receipt, granting authority, executing the pilot,
or retaining a result.
