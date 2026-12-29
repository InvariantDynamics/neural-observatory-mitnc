# B0.7 Single-Artifact Development Harness Conformance

**Status:** Implemented locally

**Evidence class:** `E1_HARNESS_IMPLEMENTATION_BEHAVIOR_ONLY`

**Execution authority:** `SINGLE_DEVELOPMENT_ARTIFACT_CONFORMANCE_SENTINEL_ONLY`

**Scientific claim authority:** `NONE`

## Goal

Implement and test the B0.6 temporal, measurement, and decoder machinery on one
fixed ephemeral development sentinel before any complete pilot is authorized.
B0.7 answers whether the harness can execute its declared mechanics—not whether
structural metrics predict decoder loss.

## Boundary

The only authorized invocation is:

- role: `development`;
- seed: `1101`;
- surface length: `96`;
- degradation: `channel_loss` at level `0.5`;
- scope: one artifact, its matched undegraded control, and its matched
  randomized-observer control;
- output: transient aggregate statuses, values, and digests in memory.

The contract binds the exact B0.6 preregistration, B0.2 generator, B0.4
distinguishability metric, and B0.5 baseline definitions. Any other seed,
artifact, length, or role fails authorization.

Decoder validation uses `[56,72)` and test uses `[80,96)`. The two eight-step
purges `[48,56)` and `[72,80)` cover the maximum frozen eight-step temporal
observation window and are never used for fitting, selection, or scoring.

## Implemented mechanics

### Training-block measurement adapter

The adapter slices observations to `[0,48)` and then applies the unchanged B0.5
estimators. Its block digest binds the full source-artifact digest, indices, and
training observations. Changing later observations cannot change the baseline
values, although provenance still detects that the full source artifact differs.

B0.4 runs unchanged because its eligible channel-loss estimator depends on the
declared task projection and static observer kernel rather than future
observation samples.

B0.3 provider execution remains unauthorized. Projection-shadow fidelity and
local-geodesic distortion therefore emit required abstentions and cannot be
treated as absent-at-random measurements or pilot evidence.

### Ridge decoder sentinel

The ridge implementation:

- uses training-only feature and target statistics;
- uses scale one for constant features;
- selects from `[1e-6, 1e-4, 1e-2, 1, 100]` on the validation block;
- breaks ties toward the smallest regularization;
- solves the regularized normal equations by partial-pivot Gaussian
  elimination with pivot tolerance `1e-12`;
- inverse-transforms predictions and scores in original task units.

### Causal Kalman decoder sentinel

The Kalman implementation:

- standardizes targets and observations from training statistics only;
- fits linear target dynamics and the neural measurement map with fixed ridge
  regularization `1e-6`;
- selects covariance floor from `[1e-6, 1e-4, 1e-2]` on validation;
- breaks ties toward the largest covariance floor;
- initializes each evaluation block with zero state and identity covariance;
- performs causal predict-then-update filtering with no smoothing;
- uses the Joseph covariance update and partial-pivot innovation solve.

Both decoders use the B0.6 normalized-squared-error definition. Decoder loss is
the artifact error minus the matched-undegraded error. Values are deliberately
not interpreted or reported as a scientific result.

## Controls

The sentinel also executes:

- a 17-step circular rotation confined to training targets `[0,48)`, while
  observations remain fixed and validation and test targets remain unshifted;
- the matched randomized observer for the same channel count;
- explicit checks that purge observations cannot affect decoder selection or
  score;
- explicit checks that post-training observations cannot affect B0.5 feature
  values;
- aggregate-only serialization checks;
- mutation tests for contract authority and live digest bindings.

No direction or expected magnitude is asserted for these controls at B0.7. The
test is deterministic execution and boundary preservation only.

## Non-goals

B0.7 does not authorize or implement:

- external formal-metric provider execution;
- a complete measurement bundle;
- iteration over all 12 development seeds or degradation artifacts;
- the B0.6 leave-one-seed-out meta-model;
- a success threshold, p-value, or multiplicity decision;
- result persistence;
- calibration, primary, or replication access;
- B1, BCI, neural, intervention, clinical, or cross-domain support.

## Risks

- The pure-Python linear algebra is bounded to small sentinel matrices and has
  not been validated as a general numerical library.
- The Kalman implementation is one exact operationalization of the B0.6 model;
  poor conditioning must produce an abstention rather than post-outcome tuning.
- Provider-owned structural metrics remain unavailable, so B0.7 cannot exercise
  or validate the complete structural comparison.
- A successful single-artifact sentinel says nothing about seed-level
  generalization or incremental predictive value.

## Validation path

```shell
python3 -m unittest tests.test_development_harness -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

## Stop condition

Stop when the exact contract and schema validate, the fixed sentinel and both
decoders are deterministic and finite or explicitly abstain, leakage and scope
mutations fail closed, output remains aggregate and ephemeral, no complete
pilot function exists, and no scientific claim is promoted.
