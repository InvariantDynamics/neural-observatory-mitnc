# B0.18 Development Activation Receipt Conformance

## Goal

Freeze and test the prospective request-and-decision boundary that a future
complete development-pilot activation must cross. B0.18 defines closed request
and decision schemas, exact upstream lineage, retention constraints, and
fail-closed semantic checks using one deterministic invented fixture.

B0.18 does not issue an activation request or decision. It establishes only
that the repository can represent and reject malformed authority objects before
any development split is consumed.

## Boundary and non-goals

The activation request and activation decision are separate authority objects.
The requester identifies one proposed run and asks for a bounded execution and
retention scope. A distinct decision object must acknowledge the exact request
digest before a future approval could become effective.

This slice does not:

- construct or submit an actual development-pilot activation request;
- approve, deny, issue, authenticate, or persist an actual decision;
- construct or issue a run-bound B0.17 preflight receipt;
- implement or expose a complete-pilot command;
- generate a development surface or execute a provider, decoder, fold, or
  estimand;
- write an invented fixture, probe an output directory, or retain a result;
- consume development, calibration, primary, or replication support;
- provide cryptographic operator-identity assurance; or
- support a scientific, neuroscience, BCI, clinical, OFS-general, or
  cross-domain claim.

The JSON schemas describe the future actual object shapes so they can be
reviewed prospectively. The B0.18 Python semantic boundary nevertheless rejects
both actual classes. Only `INVENTED_CONFORMANCE_FIXTURE` objects are
constructible and valid in this slice.

## Assumptions

- B0.13 remains the authority for the complete nominal pilot topology and
  unresolved activation blockers.
- B0.15 remains the only implemented write-path conformance sentinel and can
  write only its exact invented result fixture.
- B0.16 remains the bounded runner conformance sentinel; it does not authorize
  the complete numeric path.
- B0.17 remains a read-only, ephemeral, non-run-bound preflight sentinel.
- A future actual request must bind an exact clean source revision, run ID,
  requesting operator, request time, external output root, contract and
  provider digests, and a validated run-bound preflight receipt for the same
  run, source revision, and output root.
- A future effective approval must be single-run, single-use, time-bounded,
  persisted before use, and bound to the full canonical request digest.
- Task-level authorization evidence alone is not cryptographic identity
  assurance. Authentication and signer-verification policy require a later
  controlled boundary.

## Frozen contract surface

`protocols/b0/development-pilot-activation-receipt-conformance-v0.1.json`
binds exact bytes for:

- the B0.13 execution plan;
- the B0.15 result-package contract and result-package schema;
- the B0.16 multi-seed runner contract;
- the B0.17 runtime-preflight contract and receipt schema;
- the B0.3 metric-provider adapter contract; and
- the B0.18 request and decision schemas.

The request carries the proposed run identity, exact contract and provider
digests, run-bound preflight binding, execution scope, retention request,
payload policy, claim ceiling, and a content digest. The decision carries the
full canonical request-envelope digest, run identity, deciding operator,
decision time, authentication declaration, execution and retention grants,
blocker disposition, claim ceiling, persistence/effectiveness flags, and its
own content digest.

The request's `content_sha256` covers its mapping without that field. The
decision's request binding and the aggregate conformance result use the
canonical digest of the complete request envelope, including the request's
content digest. This makes request mutation visible at both layers.

## Evidence class and claim ceiling

The evidence class is
`E1_PROSPECTIVE_ACTIVATION_RECEIPT_SCHEMA_AND_INVENTED_FIXTURE_CONFORMANCE_ONLY`.

Passing B0.18 establishes closed shape, exact lineage, deterministic invented
fixture construction, and fail-closed request/decision cross-binding only. It
is contract and implementation-conformance evidence. It is not authorization,
pilot evidence, scientific support, or evidence that an actual identity,
approval, writer, or execution path is operational.

## Dataset and split policy

No dataset or neural payload is opened. The deterministic invented request and
decision contain identifiers, counts, declared digests, and authority flags
only. They embed no observations, latent states, task-target samples, features,
predictions, parameters, or formal-metric reports.

All B0 partitions remain unconsumed. Reserved-split access is forbidden. The
aggregate conformance result is in-memory and digest-only; the invented request
and decision are not embedded or persisted.

## Retention policy

A future grant must bind the exact run, request, and existing external output
root. Any future retained result must remain aggregate-only, preserve failures
and counterevidence, and use atomic no-clobber publication. The declared
disposition is `HOLD_FOR_ADJUDICATION_NO_AUTOMATIC_DELETION`; automatic deletion
is not used to erase negative evidence.

These are prospective constraints, not current authority. B0.15 still grants
no writer authority for an actual development result, and B0.18 grants no
retention authority.

## Baselines and negative controls

The positive conformance fixture is exactly one deterministic invented request
and its deterministic invented non-issued decision. Adversarial controls must
fail closed when they mutate:

- frozen contract or schema bindings;
- request or decision required fields and closed-object shape;
- actual request or decision classes;
- request content or full-envelope digests;
- decision-to-request, run-ID, source-revision, preflight, or output-root
  cross-bindings;
- execution, retention, persistence, or effectiveness flags; or
- split, payload, and scientific-authority ceilings.

No baseline model, decoder, feature, outcome, or hypothesis test is executed in
B0.18.

## Validation

The validation path is:

```shell
python3 -m unittest tests.test_development_activation -v
python3 -m unittest tests.test_cli tests.test_observer_surface_protocol -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
python3 -m compileall -q src scripts tests
git diff --check
```

Validation must show deterministic fixture digests, aggregate-only output,
rejection of actual authority classes, exact upstream binding, no filesystem
write, no split consumption, and no execution-ready state.

## Risks

- JSON Schema can establish structure but not authenticated human intent.
- A declared operator ID or authorization digest can be copied; B0.18 does not
  prove who issued it.
- A future run-bound preflight may become stale between issuance and execution;
  freshness and atomic consumption rules remain unresolved.
- Binding execution and retention in one approval simplifies the current gate
  but may later require separate authorities or revocation semantics.
- `HOLD_FOR_ADJUDICATION_NO_AUTOMATIC_DELETION` preserves counterevidence but
  requires a future controlled-storage lifecycle and access policy.
- Passing invented-fixture conformance can create false confidence if described
  as an actual authorization or execution capability.

## Stop condition and next gate

Stop when the contract and schemas are frozen, the deterministic invented
request and decision pass exact semantic validation, adversarial controls fail
closed, repository validation and the full suite pass, and every split remains
unconsumed.

B0.18 closes only
`prospective_activation_request_and_decision_schema_not_implemented`. The live
blockers remain:

1. `run_bound_preflight_receipt_not_issued`;
2. `execution_authorization_not_granted`; and
3. `result_retention_not_authorized`.

B0.19 is the realized successor: it specifies and tests invented run-bound
preflight receipt shape, freshness, revocation, and process-local single-use
receipt-token consumption without issuing a real receipt, requesting
activation, executing the pilot, retaining a result, or consuming a dataset
split.
