# B0.6 Development Measurement-Bundle and Decoder-Pilot Preregistration

**Status:** Frozen locally; not executed

**Evidence class:** `E1_PREREGISTRATION_CONFORMANCE_ONLY`

**Execution authority:** `PREREGISTRATION_ONLY_NO_PILOT_EXECUTION`

**Scientific claim authority:** `NONE`

## Goal

Freeze the first complete development-pilot design before composing structural
metrics, fitting a decoder, observing decoder loss, or choosing a favorable
analysis. B0.6 converts the B0.1 hypothesis into an executable specification
without granting execution authority.

The question is:

> Within the frozen development synthetic family, does one eligible,
> prespecified structural metric add seed-blocked out-of-sample prediction of
> held-out decoder-score loss beyond the three simple measurement baselines?

This remains a development diagnostic. Even a positive future pilot would not
constitute B1 evidence because only one synthetic system family is currently
defined.

## Boundary and non-goals

B0.6 binds the exact B0.1 through B0.5 artifacts and freezes how a later
execution contract must compose them. It does not:

- execute the external formal-metric provider;
- compose a measurement bundle;
- fit either decoder;
- compute a decoder outcome or meta-model estimand;
- select a threshold or run a significance test;
- consume calibration, primary, or replication support;
- retain a result package;
- provide synthetic, neural, decoder, intervention, clinical, or cross-domain
  scientific support.

The digest-bound B0.7 contract authorizes only one fixed implementation
conformance sentinel. It does not alter B0.6 or authorize the complete pilot;
that still requires a later contract after the block-bound provider path is
frozen.

## Dataset and split policy

The future pilot is restricted to the 12 frozen development seeds. Each surface
must use the canonical 96-step B0.2 generator output. The temporal partition is
strictly forward:

| Block | Indices | Use |
|---|---:|---|
| Training | `[0,48)` | Decoder fitting and training-only preprocessing |
| Purge | `[48,56)` | Discarded |
| Validation | `[56,72)` | Decoder hyperparameter selection |
| Purge | `[72,80)` | Discarded |
| Test | `[80,96)` | Decoder-score loss only |

Each purge is eight steps wide, which is not shorter than the largest frozen
temporal-observation window. No temporally aggregated validation or test sample
therefore includes an observation from the preceding scored block.

Calibration, primary, and replication remain forbidden and unconsumed. No
threshold is selected in development.

## Measurement bundle

The record unit is one synthetic-system seed, degradation artifact, and decoder
family. Joins require exact agreement on source seed, generation-payload digest,
and observer-artifact ID.

Every measurement feature is estimated from the training block `[0,48)` only.
A future complete-pilot contract must provide block-scoped adapters that
preserve the B0.3 through B0.5 equations, statuses, and lineage without exposing
validation or test observations. B0.7 covers only one B0.4/B0.5 conformance
sentinel and preserves the B0.3 provider abstention. The current whole-surface
development sentinels are conformance evidence, not pilot inputs.

Structural features are analyzed separately:

- `projection_shadow_fidelity`, adapted from the exact B0.3 provider report;
- `local_geodesic_distortion`, adapted from the exact B0.3 provider report;
- `distinguishability_collapse_rate`, from B0.4 only for its static, linear,
  noiseless, complete-orthonormal-decomposition validity domain.

The B0.5 baseline-only model contains:

- bounded declared-noise signal fraction;
- covariance effective rank;
- deterministic random-projection reconstruction error.

Baseline abstention invalidates the record. Structural abstention excludes only
that metric-specific analysis. Imputation and an unregistered combined
structural model are forbidden. If a structural metric has insufficient
eligible support, that test abstains without an estimand.

The provider's expected-distance reference and B0.4's declared task projection
are permitted only as synthetic-oracle references. Task-target samples remain
forbidden to every measurement feature, and the resulting measurements have no
deployment interpretation.

Degradation artifacts form the analysis surface. The matched undegraded
artifact is used only as the decoder-loss reference. Randomized observers are
destructive controls rather than ordinary analysis records.

## Decoder pilot

Two frozen decoder families mirror B0.1:

1. `ridge_linear` maps the current observation vector to the current
   two-dimensional task target. Feature and target preprocessing use training
   statistics only. Regularization is chosen from
   `[1e-6, 1e-4, 1e-2, 1, 100]` by validation normalized squared error, with the
   smallest regularization as the deterministic tie break.
2. `kalman_filter` fits linear-Gaussian target dynamics and a neural
   measurement model on the training block. Decoding is causal filtering,
   never smoothing. The covariance floor is selected from
   `[1e-6, 1e-4, 1e-2]` by validation normalized squared error, with the largest
   floor as the deterministic tie break.

Constant ridge features use scale one and remain present. Predictions from both
decoders are inverse-transformed and scored in the original task units.

The per-artifact score is test squared error divided by test target deviation
from the training target mean. Decoder-score loss is:

```text
artifact normalized squared error
minus matched-undegraded normalized squared error
```

Higher is worse. Values are not clipped. Zero test-target variance abstains.

## Incremental-prediction estimand

For each structural metric and decoder family separately:

```text
M0: decoder loss <- three standardized B0.5 baselines
M1: decoder loss <- M0 + one standardized structural metric
```

Both meta-models use ridge regression with intercept and fixed alpha `1e-6`.
Feature scaling and fitting occur within the training seeds of each
leave-one-seed-out fold. The fold loss is mean squared prediction error over
eligible records in the held-out seed.

For a metric-specific comparison, M0 and M1 use the identical complete-case
record set. Every one of the 12 development seeds must contribute at least one
eligible record, and every fold must retain records from all 11 training seeds;
otherwise the comparison abstains without an estimand. Constant meta-features
use scale one and remain present.

The development estimand is the macro-average across seeds of:

```text
M0 fold loss - M1 fold loss
```

Positive is directionally favorable. B0.6 registers no development significance
claim, success threshold, or hypothesis promotion. Every seed-level difference,
including negative and abstained results, must be preserved.

## Controls and leakage checks

Required controls are:

- the baseline-only `M0` ablation;
- a deterministic seed-permuted structural feature for each metric and decoder;
- a 17-step circular shift of the decoder training target;
- matched randomized observers;
- duplicate join-key rejection;
- metric direction and unit validation;
- canonical B0.2 surface regeneration;
- aggregate-only output enforcement.

The seed permutation is a nonzero cyclic rotation of the sorted development
seed IDs. Its offset is derived from the first eight big-endian bytes of the
SHA-256 digest of contract ID, metric ID, and decoder family, modulo 11 plus
one. Permutation stays within metric, decoder, and artifact condition while
preserving non-seed lineage fields. The target-shift control wraps only inside
the training block `[0,48)` while observations remain fixed; model selection
and scoring use the unshifted validation and test targets.

The design forbids target or decoder-outcome access by metric and baseline
estimators, test-block use in decoder selection, held-out-seed use in scaling or
meta-model fitting, validation- or test-observation access by measurement
features, artifact overlap across meta-model folds, eligibility changes after
outcomes are observed, and post-outcome imputation.

## Interpretation and failure policy

A future favorable development estimand would show only that the composed
implementation produced a candidate signal worth testing under a separately
authorized design. It would not show general structural observability,
neuroscientific validity, decoder improvement, or BCI function.

A zero or negative estimand, destructive-control success, provider
unavailability, excessive abstention, or decoder failure must be retained. The
appropriate response is to revise or close the candidate mechanism before
opening any reserved split—not to change eligibility, controls, or metrics
after observing the outcome.

## Risks

- B0.4 is valid only for a narrow observer class; its analysis surface is
  intentionally smaller than the other candidates.
- B0.3 validates adapted reports but does not authorize provider execution; a
  future execution contract must close that boundary explicitly.
- B0.3 geometry and B0.4 distinguishability use synthetic-oracle references;
  any predictive signal could depend on unavailable ground truth and must not
  be presented as deployable observability.
- Twelve development seeds permit implementation diagnostics, not stable
  effect-size or significance claims.
- A single switching-linear system family cannot establish B1 promotion.
- Decoder hyperparameters and the loss normalization may prove poorly
  conditioned; failures remain evidence about the design rather than authority
  to tune against test outcomes.

## Validation path

```shell
python3 -m unittest tests.test_development_pilot_preregistration -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

## Stop condition

Stop when the closed schema and contract validate, every upstream binding is
exact, mutation and no-authority tests pass, all split and leakage rules are
explicit, no pilot execution path exists, no result is retained, and no claim
is promoted.
