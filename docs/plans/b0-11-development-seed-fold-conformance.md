# B0.11 Development Seed-Fold Conformance

**Status:** Implemented conformance sentinel

**Evidence class:** `E1_TWO_SEED_FOLD_MANIFEST_IMPLEMENTATION_BEHAVIOR_ONLY`

**Scientific claim authority:** `NONE`

## Question

B0.11 answers one pre-estimand implementation question:

> Can the B0.6 seed-blocked comparison and seed-permutation structure be made
> deterministic and fail-closed for two canonical development surfaces before
> any measurement value, decoder outcome, meta-model fit, or fold loss enters
> the system?

It deliberately does not ask whether a structural metric predicts decoder
loss.

## Assumptions, baselines, and controls

The sentinel assumes only that the live B0.2 validator can establish canonical
surface lineage and that B0.10's frozen artifact and eligibility manifests are
the intended future row surface. The future M0 baseline and M1 candidate are
not instantiated; their only representation here is the requirement that both
would receive identical metric-specific row keys.

Negative controls are exact seed-scope refusal, duplicate-key atomic
abstention, malformed lineage rejection, eligibility-mutation rejection,
training/holdout condition equality, nonidentity permutation bijections, and
serialization checks that prohibit numeric or raw payloads.

## Authorized inputs

Only exact 96-step B0.2 surfaces for development seeds `1101` and `1102` are
accepted. Every other development seed and every calibration, primary, and
replication seed remain forbidden and unconsumed.

The sentinel reads only canonical surface metadata needed to derive:

- source seed and generation-payload digest;
- degradation artifact identifier, kind, and level;
- decoder-family label; and
- metric eligibility frozen by B0.10.

It does not invoke the formal-metric provider, compute feature values, fit or
score a decoder, compute outcomes or controls, or import B0.10 numeric rows.

## Row and fold manifests

Each seed contributes 22 degradation artifacts and two decoder labels, yielding
44 value-free rows per seed and 88 total. Join keys are seed, generation digest,
artifact ID, and decoder family. Duplicates, order drift, lineage drift, or
eligibility mutation invalidate the complete result without partial manifests.

For each of three structural metrics and two decoder families, each authorized
seed is held out once. The resulting 12 manifests require:

- no training/holdout seed overlap;
- no training/holdout join-key overlap;
- identical eligible artifact-condition sets across the two seeds; and
- identical future M0/M1 complete-case row keys for that metric comparison.

Projection-shadow fidelity and local-geodesic distortion have 22 eligible
artifact conditions per decoder and seed. Distinguishability collapse has eight
because its B0.4 applicability boundary excludes the other 14 artifacts. No
missing structural value is imputed.

## Required abstention

B0.6 requires every numeric fold to contain eligible rows from all 11 training
seeds. B0.11 has one training seed per fold. Therefore every manifest is
`estimand_eligible=false`, no fold loss is computed, and a successful result
must carry:

```text
INSUFFICIENT_TRAINING_SEEDS_FOR_ESTIMAND
```

This is the expected scientific behavior, not a failed test.

## Seed-permutation manifests

For each metric and decoder pair, B0.11 resolves the B0.6 material string and
cyclic-rotation algorithm over all 12 frozen development seed IDs. The six
resulting mappings must be deterministic, nonidentity, and bijective.

Only seed-ID mappings are emitted. No structural feature value is read,
copied, or permuted, and the ten non-executed seed IDs are used solely as the
frozen permutation roster.

## Output and interpretation boundary

The ephemeral result contains source digests, counts, eligibility summaries,
fold digests, permutation mappings, and the required abstention. It embeds no
row keys, measurements, outcomes, observations, states, targets, predictions,
parameters, or reports and is never written as an experiment result.

A pass establishes fold-manifest and permutation-index behavior only. It is not
a partial pilot, effect estimate, decoder result, neuroscience result, BCI
function result, clinical claim, OFS validation, or cross-domain evidence.

## Validation path, risks, and stop condition

Run `python3 scripts/validate_repository.py` and
`python3 -m unittest discover -s tests -v`. The focused tests also exercise
contract mutation, schema identity, deterministic replay, metric-local
missingness, duplicate and malformed input failure, and unauthorized seed
refusal.

The remaining risk is that metadata-only conformance cannot expose numerical
leakage in scaling or fitting. Stop at the deterministic value-free manifests
and the required insufficient-seed abstention; do not add numeric operators,
additional seeds, or result retention under B0.11 authority.

## Next gate

The smallest successor is numeric-operator conformance on non-claiming
aggregate fixtures: training-only scaling, fixed-alpha ridge mechanics, and
M0/M1 row identity. That gate should still forbid additional seed execution,
pilot fold loss, effect estimation, significance, thresholds, and retention.
