# B0.3 Formal Metric Provider Adapter Contract

**Status:** Implemented locally

**Evidence class:** `E1_ADAPTER_CONFORMANCE_ONLY`

**Execution authority:** `DEVELOPMENT_PROVIDER_ADAPTER_CONFORMANCE_ONLY`

**Scientific claim authority:** `NONE`

## Goal

Provide a typed, fail-closed boundary that can translate an externally computed
and validated Neural Geometry formal-metric report into the BCI diagnostic
namespace without copying or reimplementing the formal metric kernel.

## Boundary

Neural Geometry owns the formal metrics. Neural Observatory owns only the BCI
mapping, report lineage, abstention behavior, and claim ceiling. The frozen
adapter binds to `InvariantDynamics/neural-geometry` revision
`cf67b127c4bad0c18ee480664aa2079fb4b6fb68`, the exact formal-metric
implementation and protocol digests at that revision, and the live B0.2
development execution contract.

The adapter accepts the provider's complete report in memory so the provider
can recompute and validate it. The adapter never invokes metric calculation and
emits no states, observations, distance arrays, guidance vectors, or other
calculation inputs; its result contains aggregate scalar values, statuses, and
digests only.

## Non-goals

- No formal metric implementation or provider execution in this repository.
- No metric fitting, threshold selection, or baseline fitting.
- No calibration, primary, replication, held-out, or one-shot evaluation.
- No retained run payload, synthetic result, neural data, decoder, intervention,
  clinical claim, or cross-domain claim.
- No claim that provider identity metadata proves how a report was computed.

## Assumptions

- A future concrete provider is responsible for computing and validating the
  formal report against the bound upstream implementation.
- The caller supplies the report and its development receipt binding in one
  trusted in-memory process.
- B0.3 exercises the adapter contract with a sentinel provider only; it does
  not treat sentinel values as experimental evidence.

## Dataset and split policy

Only transient B0.2 development-role surfaces may be referenced. Calibration,
primary, and replication roles remain reserved and unconsumed. No dataset or
generated metric report may be written into Git.

## Metric mappings

| BCI diagnostic | Provider metric | Behavior |
|---|---|---|
| `projection_shadow_fidelity` | `PS_v1` | Adapt validated aggregate value |
| `local_geodesic_distortion` | `LGD_v1` | Adapt validated aggregate value |
| `distinguishability_collapse_rate` | None | Required explicit abstention |

The collapse-rate diagnostic has no canonical formal-metric equivalent. It
must remain undefined until a separate BCI-owned metric contract is frozen.

## Baselines and controls

B0.3 does not run or fit baselines. The baselines frozen in B0.1 remain
required for a future claim-bearing experiment. Adapter controls cover:

- exact provider identity mismatch;
- provider identity and validation exceptions;
- invalid validation receipts;
- formal-report header, coverage, value, unit, direction, and transform
  mutations;
- report digest and B0.2 generation-lineage mutations; and
- required abstention for the unmapped collapse-rate diagnostic.

Any provider, report, or lineage failure abstains all BCI diagnostics.

## Validation path

```shell
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

The adapter tests use a non-computing sentinel provider to verify boundary
behavior. Passing tests establish local conformance only.

## Risks

- Provider identity is asserted through the provider interface; a future
  concrete provider loader must independently verify code and protocol bytes.
- A digest binding does not prove that a report was computed from the named
  observer artifact.
- Aggregate metric mapping can appear result-like even though B0.3 has no
  scientific execution authority.

These risks are controlled by the `E1_ADAPTER_CONFORMANCE_ONLY` label, no
provider execution, digest-only lineage, explicit abstention, and a
`scientific_claim_authority` value of `NONE`.

## Stop condition

Stop when the exact provider contract is frozen, two canonical mappings work
through the sentinel provider, the unmapped metric abstains, every invalid
provider/report/lineage case fails closed, repository validation passes, and no
claim-bearing or raw payload is retained.
