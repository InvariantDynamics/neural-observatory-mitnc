# B0.1 Observer-Surface Protocol Contract

**Status:** Implemented locally

**Evidence class:** E1 contract behavior only

**Execution authority:** `CONTRACT_ONLY_NO_DATA_GENERATION`

## Goal

Freeze the first falsifiable observer-surface experiment contract before
implementing a generator, choosing thresholds, or computing a result.

## Hypothesis

Prespecified structural diagnostics will add held-out predictive information
about decoder-score loss beyond signal-to-noise ratio, effective rank, and
random-projection reconstruction error under controlled observer degradation.

## Measured objects

- **System:** six-dimensional controlled switching linear dynamical system with
  a two-dimensional task target.
- **Observer unit:** synthetic-system seed crossed with observer configuration.
- **Degradations:** channel loss, additive noise, correlated noise, temporal
  aggregation, and rotational drift.
- **Structural diagnostics:** projection-shadow fidelity, local geodesic
  distortion, and distinguishability-collapse rate.
- **Measurement baselines:** signal-to-noise ratio, effective rank, and
  random-projection reconstruction error.
- **Decoder baselines:** ridge-linear and Kalman-filter decoders.
- **Outcome:** held-out decoder-score loss.

## Split and leakage policy

- Development support may be used for fitting, debugging, and model-family
  selection.
- Calibration support may be used only for threshold selection and freezing the
  decision rule.
- Primary support is one-shot and requires explicit future authorization.
- Replication support is one-shot after primary and requires separate explicit
  authorization.
- Seeds are disjoint across all roles, all roles remain unconsumed, primary
  refitting is forbidden, and the protocol stores the exact split-manifest
  SHA-256 digest.

## Decision rule

The planned test compares baseline-only and baseline-plus-structural predictive
models out of sample, clustered by synthetic-system seed. The frozen rule uses
Holm familywise correction at alpha 0.05. Success requires a corrected result
below alpha and a cluster interval above zero. Failure means no prespecified
structural diagnostic adds predictive value. Invalid frames, missing baselines,
split-integrity failures, and nonfinite measurements require abstention.

## Controls

The B0.1 validator includes deterministic negative controls for:

- claim-ceiling inflation;
- execution-authority inflation;
- removal of a required simple baseline;
- overlap between primary and replication seeds;
- marking primary support consumed; and
- enabling primary refitting.

Future execution contracts must add shuffled structural measurements,
time-permuted outcomes, no-geometry ablations, and matched random observers
before any claim-bearing evaluation.

## Non-goals

- No synthetic generation or metric computation.
- No threshold or model selection.
- No primary or replication access.
- No neural dataset, decoder-improvement, intervention, clinical, or
  cross-domain claim.

## Validation path

```bash
python3 -m unittest tests.test_observer_surface_protocol -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

## Stop condition

Stop when the frozen records, exact digest binding, typed loader, schemas,
positive contract tests, and negative-control mutations pass without creating a
dataset or changing any split to consumed.
