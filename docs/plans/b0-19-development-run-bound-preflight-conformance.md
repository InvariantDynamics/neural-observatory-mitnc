# B0.19 Development Run-Bound Preflight Lifecycle Conformance

## Goal

Freeze and test the prospective lifecycle boundary for a future run-bound
development preflight receipt. B0.19 defines exact run, source, provider,
contract, base-preflight, output-root, issuance-time, freshness, revocation, and
single-use bindings using deterministic invented fixtures only.

The measured object is an authority-token state machine, not a neural system or
decoder:

```text
NOT_YET_VALID --time--> ISSUED --atomic transition--> CONSUMED
                                  |                 -> REVOKED
                                  `--time----------> EXPIRED
```

`NOT_YET_VALID` is an evaluation state before the receipt's validity interval.
The immutable receipt begins in `ISSUED`; `CONSUMED`, `REVOKED`, and `EXPIRED`
are terminal lifecycle states.

## Boundary and non-goals

B0.19 constructs one invented receipt envelope and invented lifecycle events in
memory. Its mutex-protected compare-state transition demonstrates that only one
concurrent invented consumption attempt can claim the receipt token.

This slice does not:

- construct, issue, authenticate, or persist an actual run-bound receipt;
- claim that an operator ID proves human identity or intent;
- submit an actual B0.18 activation request or issue a decision;
- grant execution or result-retention authority;
- create, write, or probe an output directory;
- execute a provider, surface, decoder, fold, meta-model, or estimand;
- expose a complete-development-pilot command;
- write or retain a development result;
- consume a development, calibration, primary, or replication split; or
- support a scientific, neuroscience, BCI, clinical, OFS-general, or
  cross-domain claim.

Receipt-token consumption is not dataset-split consumption. The former is an
invented authority lifecycle transition tested in memory; all dataset splits
remain untouched and unconsumed.

## Assumptions

- B0.13 remains the authority for the nominal pilot topology and unresolved
  activation blockers.
- B0.17 remains the read-only, ephemeral, non-run-bound environment preflight.
- B0.18 remains the prospective activation request/decision contract and
  rejects actual authority objects.
- A future actual run-bound receipt must use an exact clean source revision and
  exact provider, contract, run, operator, and output-root identity.
- A future actual receipt must be atomically persisted before it can become
  effective. B0.19 does not implement that persistence mechanism.
- A future actual consumer must reverify source, provider, output root, and
  freshness immediately before atomic consumption.
- Wall-clock rollback, malformed timestamps, stale receipts, and every binding
  substitution fail closed.
- The validity interval is `valid_from <= t < valid_until` and lasts exactly
  300 seconds in the invented fixture.

## Frozen contract surface

`protocols/b0/development-run-bound-preflight-lifecycle-conformance-v0.1.json`
binds exact bytes for:

- the B0.13 development execution plan;
- the B0.17 preflight contract and non-run-bound receipt schema;
- the B0.18 activation conformance contract and request schema;
- the B0.3 provider-identity contract; and
- the B0.19 run-bound receipt and lifecycle-event schemas.

The receipt schema freezes:

- run ID, operator, output-root path/device/inode, execution command, and
  single-use scope;
- repository origin, branch, revision, and cleanliness;
- exact provider revision and implementation/protocol digests;
- exact contract and schema digests;
- exact base-preflight receipt identity, digest, check status, and binding
  acknowledgements;
- issuer, issuance time, validity bounds, clock basis, and persistence status;
- lifecycle state and transition identifiers; and
- explicit no-authority, no-split, and no-scientific-claim fields.

The lifecycle-event schema binds each invented event to the canonical complete
receipt digest and run ID. An event may change only the invented receipt token:
it cannot authorize an activation request, execution, retention, persistence,
or dataset-split consumption.

## Evidence class and claim ceiling

The evidence class is
`E1_INVENTED_RUN_BOUND_PREFLIGHT_RECEIPT_LIFECYCLE_CONFORMANCE_ONLY`.

Passing B0.19 establishes deterministic invented shape, exact lineage,
freshness-boundary behavior, one-way lifecycle transitions, and in-process
mutex/compare-state single-use behavior. It does not establish actual issuance,
durable distributed atomicity, authenticated identity, authorization, runtime
readiness, pilot correctness, or scientific support.

## Dataset and split policy

No neural, synthetic-surface, feature, decoder, or result payload is opened or
generated. All B0 partitions remain unconsumed. The aggregate conformance result
contains only identifiers, states, booleans, and SHA-256 digests; it embeds
neither the invented receipt nor its lifecycle events.

## Baselines and negative controls

The positive conformance baseline is one deterministic invented receipt with:

- a zero source commit and `source_tree_clean=false` so it cannot masquerade as
  an actual clean-run receipt;
- fixed UTC issuance and five-minute validity bounds;
- exact invented base-preflight and output-root bindings; and
- no actual, execution, retention, persistence, split, or scientific authority.

Adversarial controls must reject:

- an actual receipt class;
- extra or missing fields in any closed object;
- content-digest, contract, provider, base-preflight, source, run, or
  output-root drift;
- pre-validity consumption, expired consumption, duplicate consumption, and
  transitions after revocation or consumption;
- a lifecycle actor mismatch;
- early expiration or malformed/non-UTC times;
- an event bound to another receipt or run;
- event effects that grant execution, retention, activation, persistence, or
  dataset-split consumption; and
- claim-ceiling widening.

A concurrent control submits eight invented consumption attempts against one
in-memory ledger. Exactly one must succeed.

## Validation

```shell
python3 -m unittest tests.test_development_run_bound_preflight -v
python3 -m unittest tests.test_cli tests.test_observer_surface_protocol -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
python3 -m compileall -q src scripts tests
git diff --check
```

Validation must preserve the exact three live blockers, prove that dataset
splits remain unconsumed, emit no filesystem artifact, and expose no actual
receipt issuer, writer, activation submitter, or pilot executor.

## Risks

- An in-memory mutex demonstrates process-local atomic behavior only. It does
  not establish crash-safe, multi-process, or distributed single-use behavior.
- Wall-clock freshness is vulnerable to clock error; a future actual boundary
  needs an authenticated clock source and explicit skew policy.
- A digest proves byte equality, not operator identity, intent, or scientific
  validity.
- Output-root inode/device bindings can change across filesystems or remounts;
  future operational policy must define acceptable identity and revalidation.
- A base preflight can become stale after observation, so future actual
  consumption must reverify mutable environmental facts.
- The schemas contain a prospective actual receipt shape for review, but the
  B0.19 semantic validator intentionally rejects that class.
- Successful invented lifecycle conformance can be misdescribed as run
  readiness unless the claim ceiling remains visible.

## Stop condition and next gate

Stop when all three B0.19 schemas and the contract are frozen, exact bindings
validate, deterministic freshness and lifecycle controls pass, concurrent
single-use contention admits exactly one invented claimant, repository and full
tests pass, no artifact is persisted, and every dataset split remains
unconsumed.

B0.19 closes only
`prospective_run_bound_preflight_receipt_lifecycle_conformance_not_implemented`.
The live operational blockers remain:

1. `run_bound_preflight_receipt_not_issued`;
2. `execution_authorization_not_granted`; and
3. `result_retention_not_authorized`.

B0.20 implements that successor as public-invented-HMAC integrity plus external
temporary-store persistence and one shared terminal marker. It still issues no
real receipt or decision, executes no pilot, retains no result, and consumes no
dataset split. See the
[B0.20 authenticated activation-decision persistence conformance](b0-20-development-authenticated-activation-decision-conformance.md).
