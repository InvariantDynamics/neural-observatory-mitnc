# B0.14 Development Permutation-Control Amendment

**Status:** Frozen fold-local mapping conformance; execution gate closed

**Evidence class:** `E1_FOLD_LOCAL_PERMUTATION_MAPPING_CONFORMANCE_ONLY`

**Execution authority:** `FOLD_LOCAL_SEED_ID_MAPPING_CONFORMANCE_ONLY`

**Scientific claim authority:** `NONE`

## Goal

Resolve the design conflict identified by B0.13 without weakening B0.6's
held-out-seed isolation rule and without materializing a structural-feature
value. B0.11 remains immutable evidence that the originally frozen global
12-seed mapping can be derived. B0.14 prospectively replaces that mapping only
for the future numeric destructive control.

The amendment answers:

> Can every target-seed association be broken while preventing a held-out
> seed's structural values from entering its fold's training rows?

It does not answer whether exchangeability holds, whether the control produces
a particular loss, or whether a structural metric predicts decoder loss.

## Conflict and disposition

B0.11 derives one nonidentity bijection over all 12 development seeds for each
metric and decoder. For every leave-one-seed-out fold, exactly one training
target then receives its structural feature from the held-out seed. Using that
value in training would violate B0.6's prohibition on held-out-seed use in
scaling or fitting.

B0.14 preserves the B0.11 mapping as historical metadata-conformance evidence,
not an executable numeric control. Silent reinterpretation is forbidden. The
future control is explicitly renamed a **fold-local seed association-break
diagnostic**. It is not an exact permutation test and cannot support a
randomization p-value or significance claim.

## Frozen fold-local algorithm

For each structural metric, decoder family, and held-out development seed:

1. Form the ascending 11-seed training roster by excluding the held-out seed.
2. Hash the amendment contract ID, metric ID, decoder family, and held-out seed.
3. Derive a rotation from digest bytes 0 through 7 in the range 1 through 10.
4. Apply that cyclic rotation as a derangement and bijection over the 11
   training seeds.
5. Select one training seed for the held-out target from digest bytes 8 through
   15.
6. Map the held-out target to that selected training source.

This yields 72 deterministic manifests: three metrics by two decoder families
by 12 held-out seeds. Every manifest maps all 12 targets, breaks all 12 target
associations, uses no held-out seed as a feature source, and contains 11 unique
sources. The selected training source appears twice because it supplies both
one training target and the held-out target. Therefore the full 12-target
mapping is intentionally not a bijection; only the training mapping is.

The current implementation emits seed IDs, mapping digests, and invariant
checks in memory. It accepts and produces no feature values.

## Future numeric-control semantics

If a later contract authorizes value execution, the control must retain each
target row's baseline features, decoder outcome, eligibility, degradation
condition, and join identity. It may replace only the structural feature with
the same-condition value from the manifest's source seed. Scaling is fit after
association breaking and only on fold-training rows, then applied forward.

The primary M0/M1 comparison and its estimand are unchanged. The control M1
uses the same fixed-alpha numeric operator with only the structural feature
replaced. The future control estimand remains the macro-mean across held-out
seeds of `M0 fold loss - association-break M1 fold loss`. If the control
matches or exceeds primary M1 performance, structural signal remains
unresolved or failed; it is not rescued by calling the mapping a permutation.

## Rejected alternatives

- A global 12-seed bijection leaks held-out structural values into training.
- Mapping the held-out target to itself fails to break that association.
- Removing the affected training row changes support and breaks exact
  primary/control row identity.
- Removing the control discards a preregistered destructive check.

The selected construction preserves fold isolation and target-row support at
the cost of not being a full-roster bijection. That tradeoff is explicit.

## Authority and remaining blockers

B0.14 resolves one B0.13 blocker:
`seed_permutation_fold_leakage_reconciliation_not_frozen`.

Five blockers remain:

- a generalized multi-seed runner;
- a closed external result-package schema and atomic writer;
- a read-only runtime-capacity preflight;
- explicit execution authorization; and
- explicit result-retention authority.

B0.14 exposes no pilot runner or result writer, generates no surface, invokes no
metric provider or decoder, computes no feature value, fold loss, estimand, or
p-value, consumes no split, and writes no result.

## Validation and falsifiers

Run:

```shell
python3 -m unittest tests.test_development_permutation_control -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

The amendment fails closed if a bound artifact changes, an unauthorized metric,
decoder, or seed is requested, a training mapping is not a deranged bijection,
the held-out seed appears as any source, any target maps to itself, the manifest
count differs from 72, a value-bearing payload appears, a split is consumed, or
execution or retention authority opens.

## Stop condition and next gate

Stop when the contract, schema, typed ID-only manifests, deterministic mapping
checks, mutation controls, no-value checks, and repository validation pass. Do
not materialize the association-break feature, execute a fold, or retain a
result under B0.14.

The smallest successor should close another activation prerequisite without
running the pilot. A defensible B0.15 is the external aggregate-result package
schema and atomic-writer conformance exercised only with invented fixtures and
an explicit outside-repository destination.
