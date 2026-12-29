# B0.4 BCI-Owned Distinguishability-Collapse Contract

**Status:** Implemented locally

**Evidence class:** `E1_METRIC_CONFORMANCE_ONLY`

**Execution authority:** `DEVELOPMENT_METRIC_CONFORMANCE_ONLY`

**Scientific claim authority:** `NONE`

## Goal

Define and implement the missing BCI-owned
`distinguishability_collapse_rate` diagnostic without fitting a threshold,
executing a decoder, consuming a reserved split, or treating a development
sentinel as scientific evidence.

## Measurement object

For task projection matrix \(Q\) and a complete orthonormal row basis \(B\) of
the declared observer kernel, B0.4 defines

\[
\operatorname{DCR}(Q,B)
=
\frac{\lVert Q B^\top\rVert_F^2}{\lVert Q\rVert_F^2}.
\]

The value is the fraction of squared task-projection sensitivity lying in the
observer blind subspace. It is dimensionless, lies in \([0,1]\), is invariant
to the choice of orthonormal basis for the same blind subspace, and cannot
decrease when a blind subspace is enlarged by nested inclusion.

The word *rate* does not mean a sample frequency or probability here. This
version is not decoder loss, neural ground truth, or evidence that a particular
pair of neural states has become behaviorally indistinguishable.

## Applicability and abstention

B0.4 applies only to an exact, freshly reproducible B0.2 development surface and
an observation artifact that is a member of that surface. The observer must be
static, linear, noiseless, and represented by orthonormal observed rows plus a
complete orthonormal kernel basis.

The metric abstains without a value when the surface, lineage, artifact,
dimensions, numerical values, row-space basis, kernel basis, noise model,
temporal window, time variance, or task-projection denominator is invalid or
unsupported. Stochastic, temporal, nonlinear, and time-varying
distinguishability require separately frozen estimators.

## Hypothesis and interpretation

The future B0 hypothesis is that structural diagnostics add held-out predictive
information about decoder-score loss beyond simple measurement baselines. B0.4
does not test that hypothesis. It establishes only that this one diagnostic has
a deterministic, bounded, fail-closed implementation on eligible development
sentinels.

## Baselines, controls, and splits

B0.4 fits no baseline. B0.5 owns the three simple measurement baselines. B0.4
controls cover zero and unit endpoints, monotonicity under nested channel-loss
blind spaces, basis invariance, unsupported-observer abstention, invalid-basis
rejection, artifact-membership checks, and canonical-surface regeneration.

Only development-role in-memory surfaces are used. Calibration, primary, and
replication remain unconsumed.

## Repository boundary

This is a Neural Observatory BCI-domain metric. It is not an OFS primitive and
does not modify or validate OFS. B0.3 continues to abstain for this metric; a
future bundle contract must explicitly compose the B0.3 provider adapter with
the B0.4 result.

## Validation path

```shell
python3 -m unittest tests.test_distinguishability_collapse -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

## Stop condition

Stop when the frozen contract and schema validate, eligible development
sentinels produce bounded aggregate-only results, all invalid or unsupported
observers abstain, guaranteed endpoint and monotonicity controls pass, no raw
payload is retained, and no scientific claim is promoted.
