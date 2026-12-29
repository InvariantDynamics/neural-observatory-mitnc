# B0.5 Development Measurement Baselines

**Status:** Implemented locally

**Evidence class:** `E1_BASELINE_IMPLEMENTATION_BEHAVIOR_ONLY`

**Execution authority:** `DEVELOPMENT_MEASUREMENT_BASELINES_ONLY`

**Scientific claim authority:** `NONE`

**Sequence note:** B0.4 separately implements the BCI-owned
distinguishability-collapse diagnostic. B0.5 does not consume or validate that
result; both slices remain independently claim-bounded until a future bundle
contract explicitly composes them.

## Goal

Implement the three simple measurement baselines frozen in B0.1 before any
decoder fitting or claim-bearing comparison with structural diagnostics.

## Boundary

B0.5 measures complete transient B0.2 development surfaces in memory. The
measurement inputs are each artifact's observation matrix, channel roster, and
declared observer noise standard deviation. Latent states, task targets,
decoder outcomes, and structural metrics are not baseline features.

The complete B0.2 surface is hashed for integrity before measurement. That
integrity check transitively reads the frozen payload, but latent and target
values do not enter any baseline equation.

## Non-goals

- No baseline fitting, decoder training, hyperparameter selection, or threshold
  selection.
- No structural metric execution or structural-versus-baseline comparison.
- No calibration, primary, replication, held-out, or one-shot access.
- No retained observation matrix, generated run payload, or result file in Git.
- No synthetic scientific, BCI, decoder, intervention, clinical, or
  cross-domain claim.

## Dataset and split policy

The only permitted data surface is the deterministic B0.2 synthetic oracle
under a seed in the frozen development partition. Calibration, primary, and
replication partitions remain reserved and unconsumed. B0.5 emits only an
in-memory aggregate package bound to the B0.2 generation payload digest.

## Input representation and target

- **Input:** time-by-channel observation matrix in lexicographic channel-ID
  order, plus the declared observer noise standard deviation.
- **Target:** none.
- **Labels:** none.
- **Decoder outcome:** forbidden.
- **Structural diagnostic:** forbidden.

## Frozen baseline estimators

### Signal-to-noise ratio

The inherited baseline name is implemented as a finite bounded signal-fraction
proxy, not a physical or calibrated decibel SNR:

```text
total_power = mean(square(channel-centered observations))
noise_power = declared_noise_standard_deviation ** 2
signal_power = max(total_power - noise_power, 0)
value = signal_power / (signal_power + noise_power)
```

The value is in `[0, 1]` and higher is better. Zero total signal-plus-noise
energy abstains.

### Effective rank

Effective rank is the exponential spectral entropy of the population
covariance eigenvalues above `max_eigenvalue * 1e-12`. A deterministic
symmetric Jacobi eigensolver avoids a third-party runtime dependency. Zero
positive covariance energy abstains.

### Random-projection reconstruction error

Channel-centered observations are projected into a deterministic random
orthonormal subspace of dimension `max(1, floor(channel_count / 2))`. The
normalized squared residual is reported in `[0, 1]`, where lower is better.
The basis seed is the contract ID crossed with source seed and channel count;
channel IDs are sorted before projection. Zero centered energy abstains.

## Controls and leakage checks

- Exact contract and live B0.1/B0.2 digest binding.
- Complete-surface payload digest validation and canonical B0.2 regeneration
  before measurement.
- Deterministic repeat measurement.
- Exact channel-reordering invariance.
- Noise-free scale invariance across a nine-order-of-magnitude rescaling.
- Zero-energy abstention.
- Nonfinite observation rejection.
- Tampered surface rejection.
- Self-consistently re-digested but noncanonical surface rejection.
- Aggregate-output inspection for absent observations, latent states, task
  targets, decoder outcomes, and structural metrics.

## Interpretation plan

Passing B0.5 tests means only that the simple baseline implementations conform
to their frozen local equations on transient development sentinels. It does not
show that the baselines are scientifically adequate, that structural metrics
beat them, or that any decoder outcome is predictable.

## Risks

- The bounded signal fraction uses declared synthetic noise metadata and will
  need a separately frozen estimator for real neural datasets.
- Effective rank depends on centering, covariance normalization, and numerical
  tolerance, all of which are therefore contract fields.
- A single deterministic random projection is a reproducibility control, not
  an uncertainty distribution or inferential comparator.
- Development inspection could influence a later analysis design; calibration
  and one-shot roles therefore remain closed.

## Validation path

```shell
python3 scripts/validate_repository.py
python3 -m unittest tests.test_measurement_baselines -v
python3 -m unittest discover -s tests -v
```

## Stop condition

Stop when all three baselines are deterministic and finite on the complete
development surface, declared failure cases abstain or reject, aggregate output
contains no raw payload, the repository validator and full test suite pass,
and no reserved split is accessed or marked consumed.
