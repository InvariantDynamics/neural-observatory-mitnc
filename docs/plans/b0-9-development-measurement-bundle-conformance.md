# B0.9 Development Measurement Bundle Conformance

**Status:** Implemented locally

**Evidence class:** E1 measurement-bundle composition behavior only

**Execution authority:** `SINGLE_ARTIFACT_MEASUREMENT_BUNDLE_CONFORMANCE_SENTINEL_ONLY`

## Goal

Close the record-composition boundary between the independently bounded B0.4,
B0.5, B0.7, and B0.8 outputs without authorizing the complete B0.6 pilot.

B0.9 answers one implementation question:

> Can the fixed development artifact's aggregate structural measurements,
> simple baselines, decoder losses, and destructive controls be joined into the
> exact preregistered record unit without lineage drift, duplicate keys,
> post-hoc normalization, imputation, or raw-payload access?

It does not test whether any structural feature predicts decoder loss.

## Frozen scope

- development seed `1101`;
- 96-step synthetic surface;
- channel-loss artifact at level `0.5`;
- exact B0.7 and B0.8 sentinel outputs;
- decoder families `ridge_linear` and `kalman_filter`;
- exactly two composed records;
- one ephemeral invocation;
- no other seed, degradation, calibration, primary, or replication support.

The record unit is:

`synthetic_system_seed × degradation_artifact × decoder_family`

The join key is the source seed, generation payload digest, observer artifact
ID, and decoder family. The observer artifact digest and training-block digest
must also agree across components.

## Component mapping

Each decoder-family record contains six aggregate features in frozen order.

Baseline features from the B0.7 training-block B0.5 adapter:

1. `signal_to_noise_ratio`;
2. `effective_rank`;
3. `random_projection_reconstruction_error`.

Structural features:

4. `projection_shadow_fidelity` from the B0.8-adapted `PS_v1` value;
5. `local_geodesic_distortion` from the B0.8-adapted `LGD_v1` value;
6. `distinguishability_collapse_rate` from the B0.7-embedded B0.4 result.

The B0.3 collapse-rate diagnostic must still carry its required unmapped
abstention. B0.9 does not convert that abstention into a value; it explicitly
selects the separately owned B0.4 result under the frozen composition contract.

Each record also contains:

- the B0.7 held-out decoder-score loss for its decoder family;
- the corresponding shifted-training-target control loss;
- the corresponding matched-randomized-observer control loss.

No value is recomputed, standardized, imputed, clipped, or selected in B0.9.

## Atomic failure behavior

B0.9 emits no partial records. The entire bundle abstains if any of the
following occurs:

- source, artifact, or training-block lineage mismatch;
- component contract-digest mismatch;
- invalid top-level component status;
- missing, duplicate, abstained, or nonfinite feature;
- missing or duplicate decoder-family outcome or control;
- status, direction, or unit mismatch;
- unexpected decoder-family or feature coverage;
- raw-payload policy violation.

Both aggregate component mappings are bound into the bundle by canonical
SHA-256 digests. The successful bundle has a separate digest over lineage,
component digests, and the two aggregate records.

## Claim boundary

A passing B0.9 sentinel establishes only that one synthetic artifact can be
composed into the preregistered row shape under deterministic local checks. It
does not establish:

- incremental predictive value;
- feature usefulness or superiority;
- a relationship that generalizes across seeds or degradation families;
- a complete B0.6 development pilot result;
- B1 synthetic support;
- neural, BCI, biological, clinical, or medical validity;
- OFS or cross-domain validity.

The ephemeral records and component outputs are not persisted.

## Stop condition

Stop when two unique decoder-family rows compose deterministically, all six
features and three outcome/control measures preserve their exact metadata and
lineage, every adversarial mismatch abstains atomically, serialization contains
no raw payload, repository validation passes, and no result is retained.
