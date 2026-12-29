# B0.8 Development Provider Bridge Conformance

**Status:** Implemented locally

**Evidence class:** E1 provider-bridge implementation behavior only

**Execution authority:** `SINGLE_TRAINING_BLOCK_PROVIDER_BRIDGE_CONFORMANCE_SENTINEL_ONLY`

## Goal

Close the missing execution boundary between the B0.3 non-executing formal
metric adapter and the exact B0.7 development sentinel without authorizing the
complete B0.6 pilot.

B0.8 answers one implementation question:

> Can Neural Observatory verify and execute the exact pinned Neural Geometry
> provider, construct its formal inputs from the fixed B0.7 training block,
> validate the returned report with the same provider revision, and adapt only
> aggregate values through B0.3?

It does not test whether the diagnostics predict decoder loss.

## Frozen scope

- development seed `1101`;
- 96-step synthetic surface;
- channel-loss artifact at level `0.5`;
- training indices `[0,48)` only;
- all 1,128 unordered pairs among those 48 samples;
- one ephemeral invocation;
- no calibration, primary, replication, or complete-pilot execution.

The source artifact digest is retained in lineage. Distances and the local
radius are calculated only from the training block. Future-block values cannot
enter those calculations.

## Exact provider identity

B0.8 consumes the provider identity already frozen in B0.3. It verifies:

1. the local provider repository's exact `origin` URL;
2. availability of the exact named commit;
3. the implementation bytes read from that commit, not from the working tree;
4. the protocol file bytes and its canonical JSON digest;
5. the provider's own validation result after report construction.

The verified Git objects are copied into a temporary minimal Python package for
isolated execution and discarded afterward. Uncommitted or newer Neural
Geometry working-tree code is never imported.

## Formal input semantics

The provider receives a complete formal report input because its v1 validator
recomputes the report. B0.8 freezes every required field:

- expected distances are Euclidean distances between synthetic oracle states;
- observed distances are Euclidean distances between the channel-loss
  observations on the same exact pairs;
- the synthetic units are declared commensurate, so scale is fixed to one and
  no calibration support is used;
- the local radius is the median positive expected distance on the fixed pair
  support;
- coverage is observer spatial rank divided by the six-dimensional declared
  state;
- the stability control flips the sign of the first observed coordinate, an
  orthogonal transformation that must preserve Euclidean distances;
- topology is explicitly false and bound as a no-topology-claim control;
- two identical fixed unit vectors satisfy the provider's guidance input
  contract only and have no scientific or neural interpretation.

The topology and guidance fields are conformance scaffolding. Their provider
values are not adapted into the BCI measurement bundle and cannot support a
topology, guidance, neuroscience, or OFS claim.

## Adaptation and output

The complete provider report exists in memory only. The unchanged B0.3 adapter
maps:

- `PS_v1` to `projection_shadow_fidelity`;
- `LGD_v1` to `local_geodesic_distortion`.

`distinguishability_collapse_rate` still has no canonical provider mapping and
must abstain in B0.3. Its eligible B0.4 value remains separately owned. A later
bundle contract must compose those sources explicitly.

The B0.8 result contains only aggregate adapted values, statuses, provider
identity, support counts, and digests. It excludes latent states,
observations, pairwise distances, calculation inputs, and the formal report.
Any provider, lineage, report, or adapter failure returns an aggregate
abstention without metric values.

## Claim boundary

A passing B0.8 sentinel establishes only that the exact-revision bridge behaves
according to the frozen local contract on one synthetic training block. It is
not:

- a retained experiment result;
- evidence for the B0.6 incremental-prediction hypothesis;
- validation on neural or human data;
- evidence of decoder improvement;
- topology or mechanism recovery;
- clinical or medical evidence;
- evidence that OFS generalizes across domains.

## Stop condition

Stop when the exact provider bytes are independently verified, one fixed
training-block request validates through the provider, the two mapped values
adapt through B0.3, the unmapped diagnostic abstains, provider drift fails
closed, aggregate serialization contains no raw inputs, full repository tests
pass, and no sentinel or formal report is persisted.
