# B0.21 Development Activation-Transaction Coordinator Conformance

## Goal

Freeze and test the smallest failure-safe coordinator boundary between the
invented B0.19 run-bound receipt, the invented B0.20 authenticated-decision
envelope, an execution-start record, a preserved failure, and a no-result
retention disposition.

The measured object is an immutable external transaction journal:

```text
PREPARED
   |
   | atomic combined invented claim record
   v
START_RECORDED
   |
   | authority-blocked failure record
   v
FAILURE_RECORDED
   |
   | no-result disposition
   v
RETENTION_DISPOSITION_RECORDED
```

The start record combines three conformance facts in one no-clobber file:

1. invented receipt-consumption semantics were acknowledged;
2. invented decision-token consumption semantics were acknowledged; and
3. execution-start intent was recorded while actual execution remained false.

It does not consume the separate B0.19 or B0.20 token resources or claim a
distributed atomic transaction.

## Boundary and non-goals

B0.21 persists only one exact invented transaction and three exact invented
events to a caller-supplied external temporary directory. The only accepted
path terminates in an authority-blocked failure and `NO_RESULT_NOT_RETAINED`.

This slice does not:

- issue or consume an actual run-bound receipt;
- authenticate a real operator or consume an actual authorization token;
- provide distributed atomicity, compensation, resume, or retry;
- grant execution or result-retention authority;
- expose or invoke a complete-development-pilot command;
- start an actual execution process;
- generate a surface or execute a provider, decoder, fold, or meta-model;
- write or retain a development-pilot result;
- consume a development, calibration, primary, or replication split; or
- support a scientific, neuroscience, BCI, clinical, OFS-general, or
  cross-domain claim.

`execution_start_recorded=true` describes the invented journal event only.
`actual_execution_started=false` remains invariant in every record and result.

## Assumptions

- B0.19 remains the source of the exact invented run-bound receipt digest and
  no-authority semantics.
- B0.20 remains the source of the exact invented authenticated-decision
  envelope and token digests. Its public fixture key authenticates no person.
- A combined invented start record is safer than pretending the two separate
  conformance token mechanisms participate in a distributed transaction.
- The external store already exists, is outside the repository, is a directory,
  and is not a symbolic link.
- Same-directory temporary files, fsync, hard-link no-clobber publication,
  directory fsync, mode verification, and read-back establish only the tested
  local-filesystem persistence behavior.
- Every event binds the exact canonical digest of its predecessor.
- Failure must be recorded after start; retention disposition must be recorded
  after failure; all reordered paths fail closed.
- Automatic retry and resume are forbidden.

## Frozen contract surface

`protocols/b0/development-activation-transaction-coordinator-conformance-v0.1.json`
binds exact bytes for:

- the B0.19 lifecycle contract and receipt schema;
- the B0.20 authenticated-decision contract and envelope schema;
- the B0.15 aggregate result-package schema; and
- all three B0.21 schemas.

The transaction freezes:

- transaction, fixture, and invented run identity;
- exact receipt ID, digest, class, and non-issued status;
- exact authenticated envelope ID, digest, token ID, non-identity status, and
  non-effective decision status;
- the single allowed failure-only state path;
- no automatic retry; and
- explicit no-authority and no-claim ceilings.

Each event freezes its predecessor record type, ID, and canonical digest. The
start event records the combined invented claim; the failure event records
`AUTHORITY_BLOCKED_BEFORE_EXECUTION`; the terminal disposition records
`NO_RESULT_NOT_RETAINED`.

## Evidence class and claim ceiling

The evidence class is
`E1_INVENTED_ACTIVATION_TRANSACTION_FAILURE_PATH_CONFORMANCE_ONLY`.

Passing B0.21 establishes deterministic invented transaction shape, strict
event ordering, canonical predecessor binding, single-winner start recording,
local atomic publication, crash cleanup, failure preservation, and explicit
no-result disposition. It does not establish identity, actual token
consumption, distributed atomicity, run authority, execution correctness,
runtime performance, result retention, or scientific support.

## Dataset and split policy

No neural, synthetic-surface, feature, decoder, prediction, model, fold, or
result payload is opened or generated. Every B0 partition remains unconsumed.
Persistent records contain identifiers, digests, fixed timestamps, state names,
and no-authority booleans only. The aggregate conformance result remains in
memory.

## Baselines and negative controls

The positive baseline is one deterministic transaction and the exact ordered
three-event failure path.

Adversarial controls reject:

- contract, schema, receipt, envelope, token, run, or claim-ceiling drift;
- an actual-authority mutation even when the content digest is recomputed;
- missing, repository-internal, symbolic-link, or existing destinations;
- duplicate start publication and eight-way concurrent start contention;
- failure before start and disposition before failure;
- actor or fixed-time substitution;
- predecessor content, digest, state, or event-type tampering;
- retry, resume, overwrite, and out-of-order publication; and
- injected file-fsync and directory-fsync failures, with no temporary or
  unverified destination retained.

Exactly one of eight concurrent invented start-record attempts may succeed.

## Validation

```shell
python3 -m unittest tests.test_development_activation_transaction -v
python3 -m unittest tests.test_cli tests.test_observer_surface_protocol -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
python3 -m compileall -q src scripts tests
git diff --check
```

Validation must preserve the same three live blockers, show no repository-local
runtime output, prove every dataset split remains unconsumed, and expose no
actual receipt consumer, identity adapter, execution command, pilot executor,
or result-retention operation.

## Risks

- The combined start record is a local journal fact, not proof that independent
  resources were committed atomically.
- A hard-link no-clobber result on the tested filesystem is not a distributed
  lock, consensus protocol, or guarantee for every network filesystem.
- A crash after durable publication but before caller acknowledgement creates
  an ambiguous caller outcome; the persisted record remains authoritative.
- Deleting an unverified publication after directory-fsync failure is a
  best-effort cleanup path.
- Fixed invented times do not validate wall-clock integrity or skew policy.
- A digest proves byte equality, not identity, intent, authorization, or
  scientific validity.
- `START_RECORDED` can be misread as actual execution unless the
  `actual_execution_started=false` invariant stays visible.

## Stop condition and next gate

Stop when the contract and three schemas are frozen, exact bindings validate,
the deterministic failure path passes, ordering and predecessor controls fail
closed, concurrent start contention admits exactly one winner, crash cleanup
passes, repository and full tests pass, and every dataset split remains
unconsumed.

B0.21 closes only
`prospective_activation_transaction_coordinator_conformance_not_implemented`.
The live operational blockers remain:

1. `run_bound_preflight_receipt_not_issued`;
2. `execution_authorization_not_granted`; and
3. `result_retention_not_authorized`.

No additional invented conformance slice can resolve those operational facts.
The next gate is an explicit human review of whether to design an actual
identity, receipt-issuance, execution-authorization, and retention workflow—or
to keep the pilot closed. Any actual run, result retention, or development-split
consumption requires separate task-level authorization.
