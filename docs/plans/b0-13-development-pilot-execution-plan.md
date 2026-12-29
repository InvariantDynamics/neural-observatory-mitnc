# B0.13 Complete Development-Pilot Execution Plan

**Status:** Frozen plan; execution gate closed

**Evidence class:** `E1_COMPLETE_DEVELOPMENT_EXECUTION_PLAN_CONFORMANCE_ONLY`

**Execution authority:** `COMPLETE_DEVELOPMENT_EXECUTION_PLAN_VALIDATION_ONLY`

**Scientific claim authority:** `NONE`

## Goal

Freeze the complete 12-seed development-pilot topology before implementing or
authorizing a runner. B0.13 resolves the nominal row counts, eligibility
surfaces, fold counts, control flow, future result contents, failure behavior,
and activation prerequisites that were still distributed across B0.6 and the
B0.10 through B0.12 conformance slices.

The contract answers:

> Is the proposed complete development run specified tightly enough that a
> future executor cannot choose its rows, folds, scaling, controls, output, or
> failure policy after observing outcomes?

It does not answer whether the pilot can execute or whether a structural metric
predicts decoder loss.

## Boundary and non-goals

B0.13 binds the exact split manifest, B0.6 preregistration, B0.10 degradation
matrix, B0.11 seed-fold contract, and B0.12 independently cross-checked numeric
operators. It validates and exposes a typed plan only.

It does not:

- generate a synthetic surface or consume a development seed;
- generalize or invoke the single-seed B0.10 runner;
- execute the formal-metric provider, feature estimators, decoders, or controls;
- materialize a seed-permuted structural value;
- fit M0, M1, or a permuted control model on development records;
- compute a fold loss, seed-level difference, estimand, uncertainty interval,
  significance value, or threshold;
- create a checkpoint, result schema, output directory, or result package;
- access calibration, primary, replication, neural, or human-subject data; or
- support B1, neuroscience, BCI-function, clinical, OFS, or cross-domain claims.

## Frozen nominal topology

The future run is restricted to development seeds `1101` through `1112`, each
using the canonical 96-step B0.2 surface. Every seed has 22 degradation
artifacts and two decoder families, yielding a nominal 44 aggregate rows per
seed and 528 rows across the planned pilot.

The six comparison units are three structural metrics crossed with ridge and
Kalman decoder families. Each comparison has 12 leave-one-seed-out folds, for
72 folds in total.

Nominal metric-specific support is:

| Structural metric | Rows across both decoders | Rows per decoder comparison | Training/holdout rows per fold |
|---|---:|---:|---:|
| Projection-shadow fidelity | 528 | 264 | 242 / 22 |
| Local-geodesic distortion | 528 | 264 | 242 / 22 |
| Distinguishability collapse | 192 | 96 | 88 / 8 |

These are topology expectations, not observed records. B0.6 failure and
abstention rules remain authoritative: a comparison requires at least one
eligible record from every development seed and all 11 training seeds in every
fold. Structural missingness remains metric-local and is never imputed.

## Ordered future execution graph

The frozen graph is:

1. Validate exact contracts, provider identity, runtime, authorization, and
   external output bindings without generating data.
2. Generate one canonical surface for each development seed in memory.
3. Compose one B0.10-equivalent 22-artifact matrix per seed.
4. Join matrices atomically in canonical seed, artifact, and decoder order.
5. Derive metric-specific complete-case rows and 12 seed-blocked folds.
6. Validate fold-safe permutation semantics or abstain before materializing any
   permuted structural value.
7. Fit M0, M1, and permuted M1 using training-seed statistics only.
8. Compute held-out fold losses and preserve all seed-level differences.
9. Compute six development estimands and six permutation-control estimands.
10. Assemble one externally stored, aggregate-only result package for separate
    adjudication.

Parallel seed execution is permissible only if it produces identical canonical
ordering and digests. Partial seed matrices cannot enter an estimand. Automatic
retries, threshold relaxation, and repository-local generated payloads are
forbidden.

## Meta-model and controls

For each metric and decoder separately, M0 uses the three standardized B0.5
baselines and M1 adds exactly one standardized structural metric. The models
use identical complete-case join keys, population scaling from the 11 training
seeds only, constant-feature scale one, an unpenalized intercept, and fixed
ridge alpha `0.000001`.

The fold loss is held-out-seed mean squared prediction error. The seed-level
difference is `M0 loss - M1 loss`; the development estimand is its macro-mean
over all 12 seeds. Positive is favorable, but B0.13 freezes no success
threshold or significance claim. Every negative, zero, nonfinite failure, and
abstention must be preserved.

The seed-permutation control is not yet executable. B0.11 freezes a nonidentity
bijection across the full 12-seed roster. In any leave-one-seed-out fold, that
bijection necessarily maps one training row to a structural value sourced from
the held-out seed. Materializing it before fitting would conflict with B0.6's
prohibition on held-out-seed use in scaling or fitting. B0.13 preserves this as
an unresolved design conflict rather than silently changing the permutation or
weakening the leakage rule.

Target-shift and matched-randomized-observer losses remain unchanged B0.6/B0.10
record controls. Duplicate joins fail atomically, and unit/direction checks
precede fold construction.

## Future result boundary

B0.13 lists the mandatory sections of a future aggregate result package,
including run and environment receipts, source and matrix statuses, row and
fold lineage digests, permutation lineage, every fold loss and seed-level
difference, all six primary and control estimands, failures, counterevidence,
and the active claim ceiling.

The result schema and writer do not yet exist. Current retention authority is
`NONE`. Raw observations, latent states, target samples, predictions, model
parameters, and formal provider reports are excluded from the future package.

## Activation blockers

The gate is explicitly `CLOSED_NO_EXECUTION_AUTHORITY`. Execution requires all
of the following under later contracts:

- a generalized all-development-seed matrix runner with exact B0.10
  equivalence tests;
- a closed external aggregate-result schema and atomic writer;
- a read-only runtime, provider, capacity, and output-root preflight receipt;
- a digest-bound authorization naming operator, run ID, time, and external
  output root;
- a clean repository and exact dependency-revision receipt; and
- an explicit abort/resume policy with no automatic retry; and
- a frozen reconciliation between the full-roster permutation algorithm and
  the held-out-seed leakage prohibition.

None is implied by a passing B0.13 validator.

## Validation and falsifiers

Run:

```shell
python3 -m unittest tests.test_development_pilot_execution_plan -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

The plan fails if a bound artifact changes, a split is consumed, any nominal
count diverges from frozen upstream manifests, M0/M1 rows can differ, scaling
can see a held-out seed, a permutation mapping is missing, result retention is
enabled, an activation blocker disappears without its artifact, or an executor
appears in the B0.13 module.

## Stop condition and next gate

Stop when the closed contract, typed validator, schema identity, derived counts,
mutation controls, no-executor checks, and repository validation pass. Do not
implement the runner, create output state, or request execution under B0.13.

The smallest successor is B0.14: reconcile the seed-permutation control with
the held-out-seed leakage prohibition through an explicit preregistration
amendment or a new versioned control contract. That contract-only slice must
choose and justify fold-local permutation, row exclusion, or control removal;
it must not materialize values or open any seed or execution gate.
