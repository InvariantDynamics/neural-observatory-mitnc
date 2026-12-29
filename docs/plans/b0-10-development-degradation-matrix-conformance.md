# B0.10 Development Degradation Matrix Conformance

**Status:** Implemented conformance sentinel
**Evidence class:** `E1_DEGRADATION_MATRIX_IMPLEMENTATION_BEHAVIOR_ONLY`
**Scientific claim authority:** `NONE`

## Question

B0.10 answers one implementation question:

> Can the exact B0.6 aggregate record and missingness rules be executed across
> every frozen degradation artifact for one authorized development seed,
> without changing B0.4 through B0.9 semantics or silently converting metric
> ineligibility into complete-case selection?

It does not ask whether structural diagnostics predict decoder loss. It does
not fit the preregistered meta-model and does not estimate incremental
predictive value.

## Frozen scope

The sentinel accepts only development seed `1101` and a 96-step B0.2 surface.
Its analysis manifest is the exact B0.1 degradation surface:

| Degradation | Levels | Artifacts |
|---|---|---:|
| Channel loss | `0`, `0.1`, `0.25`, `0.5`, `0.75` | 5 |
| Additive noise | `0`, `0.05`, `0.1`, `0.2`, `0.4` | 5 |
| Correlated noise | `0`, `0.25`, `0.5`, `0.75` | 4 |
| Temporal aggregation | `1`, `2`, `4`, `8` | 4 |
| Drift | `0`, `0.1`, `0.25`, `0.5` | 4 |
| **Total** |  | **22** |

The complete B0.2 surface contains 28 artifacts because it also carries one
undegraded control and five matched randomized-observer controls. Those six
controls support measurement and destructive-control construction; they are
not B0.10 analysis rows.

Each degradation artifact produces one `ridge_linear` row and one
`kalman_filter` row, for 44 expected aggregate records.

## Reused mechanics

B0.10 does not introduce new measurement equations or decoders. Per artifact,
it reuses:

- B0.7 training block `[0,48)` and B0.5 training-block baseline adapter;
- the unchanged B0.4 distinguishability estimator and abstention boundary;
- B0.7 ridge, causal Kalman, 17-step shifted-target, and matched randomized-
  observer decoder mechanics;
- B0.8 formal-input semantics, pinned provider revision verification, isolated
  execution, complete-report validation, and unchanged B0.3 adaptation; and
- B0.9 feature, outcome, control, lineage, direction, unit, and join semantics.

The B0.10 provider support identifiers use a separate namespace, but the
scientific inputs and provider semantics remain unchanged. The two
channel-loss `0.5` records must equal the B0.9 record mappings exactly.

## Metric eligibility and missingness

Projection-shadow fidelity and local-geodesic distortion are expected to be
eligible for all 22 artifacts and all 44 rows.

B0.4 can measure distinguishability collapse only for a static, linear,
noiseless observer with a complete orthonormal kernel basis. That boundary
admits all five channel-loss artifacts plus the zero-degradation forms of
additive noise, temporal aggregation, and drift: eight artifacts and 16 rows.
The other 14 artifacts produce 28 expected feature-level abstentions.

An unsupported distinguishability feature remains in its row with:

- `value=null`;
- `source_status=ABSTAIN_UNSUPPORTED_OBSERVER`;
- `metric_eligible=false`; and
- an explicit exclusion reason.

No imputation is allowed. The row is not discarded merely because that metric
is outside its applicability boundary, and no combined structural estimand is
invented for unavailable features.

Baseline abstention removes both decoder rows for that artifact. A decoder or
control abstention removes only the affected decoder row. Provider identity or
execution failure, manifest or lineage failure, or a duplicate join key
invalidates the matrix atomically and emits no records.

## Output boundary

The successful sentinel emits only transient aggregate rows, feature statuses,
eligibility counts, lineage digests, component digests, and the B0.9 reference
digest. It embeds no observations, latent states, task targets, predictions,
model parameters, calculation inputs, or formal reports. The run is not
persisted as an experiment result.

## What a passing sentinel establishes

A pass establishes that the all-degradation matrix can be composed
deterministically for one synthetic development seed, that declared
ineligibility survives as auditable missingness, and that the prior B0.9 slice
has not drifted.

It does not establish a structural-diagnostic effect, a decoder improvement,
earlier warning, neuroscience validity, BCI function, clinical relevance, OFS
validity, or transfer to another domain. No development-pilot result exists.

## Next gate

The smallest defensible successor is a two-seed, seed-blocked fold-construction
conformance sentinel. It should test training/holdout isolation, per-metric
eligibility sets, and within-seed permutation plumbing without fitting the full
12-seed model or producing an effect estimate. A separate frozen execution
contract remains necessary before any complete pilot or retained evidence
package.
