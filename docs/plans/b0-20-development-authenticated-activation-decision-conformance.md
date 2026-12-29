# B0.20 Development Authenticated Activation-Decision Persistence Conformance

## Goal

Freeze and test the smallest persistent successor to B0.19: deterministic
message authentication for one invented activation-decision binding, atomic
external persistence, and one durable terminal transition for an invented
single-use conformance token.

The measured object is a persistence and integrity boundary:

```text
invented B0.18 decision digest + invented B0.19 receipt digest
                              |
                              v
             public invented HMAC envelope
                              |
                    atomic no-clobber write
                              |
                              v
                     PERSISTED_UNUSED
                       /           \
              atomic claim     atomic claim
                   /               \
             CONSUMED             REVOKED
```

All terminal transitions compete for one shared marker file. This prevents a
concurrent consume and revoke operation from both succeeding.

## Boundary and non-goals

B0.20 uses a public, invented, non-secret HMAC key fixture and writes only the
exact invented envelope and one invented lifecycle event to a caller-supplied
external temporary directory.

This slice does not:

- store or use a real credential, secret, key-management service, or identity;
- authenticate a person, prove intent, or provide non-repudiation;
- construct, issue, or persist an actual run-bound preflight receipt;
- submit an actual activation request or issue, approve, deny, or persist an
  actual activation decision;
- grant execution or result-retention authority;
- expose or run a complete-development-pilot command;
- execute a provider, surface, decoder, fold, meta-model, or estimand;
- write or retain a development-pilot result;
- consume any dataset split; or
- support a scientific, neuroscience, BCI, clinical, OFS-general, or
  cross-domain claim.

Invented conformance-token consumption is not dataset-split consumption. The
HMAC proves only integrity under the exact public fixture key; because the key
is public, it provides no security or identity assurance.

## Assumptions

- B0.18 remains the authority for the prospective request and decision shapes;
  its constructible decision remains invented, non-issued, and non-effective.
- B0.19 remains the authority for the prospective run-bound receipt shape; its
  constructible receipt remains invented, non-issued, and non-effective.
- Exact upstream decision and receipt canonical digests are frozen into B0.20.
- The external store already exists, is a directory, is outside the repository,
  and is not a symbolic link.
- Same-directory temporary files and hard links provide the local-filesystem
  no-clobber primitive tested by this slice.
- File fsync, directory fsync, mode verification, byte read-back, and digest
  verification are required before publication is accepted.
- `valid_from <= t < valid_until`; expired terminal claims fail before any
  marker is persisted.
- A real deployment would require a different credential class, authenticated
  identity provider, protected key lifecycle, audit policy, and explicit task
  authorization. None is provided here.

## Frozen contract surface

`protocols/b0/development-authenticated-activation-decision-conformance-v0.1.json`
binds exact bytes for:

- the B0.18 activation contract, request schema, and decision schema;
- the B0.19 lifecycle contract and run-bound receipt schema;
- the B0.15 aggregate result-package schema; and
- the B0.20 envelope and lifecycle-event schemas.

The envelope freezes:

- exact invented B0.18 decision ID, digest, class, status, and non-effective
  state;
- exact invented B0.19 receipt ID, digest, class, and no-authority state;
- public invented key ID, credential ID, claimed operator ID, algorithm, and
  key fingerprint;
- the signed-payload digest and HMAC-SHA256 value;
- invented token ID, run ID, validity interval, single-use policy, and no
  execution, retention, or split authority; and
- an explicit no-claim ceiling.

The lifecycle event binds the canonical complete envelope digest, token ID, and
run ID. One event can affect only the invented token and is published through a
shared terminal filename.

## Evidence class and claim ceiling

The evidence class is
`E1_INVENTED_AUTHENTICATED_DECISION_PERSISTENCE_AND_SINGLE_USE_AUTHORIZATION_CONFORMANCE_ONLY`.

Passing B0.20 establishes deterministic HMAC fixture behavior, exact lineage
binding, local external atomic publication, crash cleanup, no-clobber
semantics, and persistent single-terminal-claim behavior on the tested local
filesystem. It does not establish operator identity, production cryptographic
security, distributed consensus, actual authorization, pilot correctness,
runtime performance, or scientific support.

## Dataset and split policy

No neural, synthetic-surface, feature, decoder, or result payload is opened or
generated. All B0 partitions remain unconsumed. The persisted invented files
contain only identifiers, booleans, fixed timestamps, policy labels, and
SHA-256 digests. The aggregate conformance result remains in memory.

## Baselines and negative controls

The positive conformance baseline is one exact invented envelope with:

- the frozen non-effective B0.18 decision digest;
- the frozen non-effective B0.19 receipt digest;
- the public invented non-secret key fingerprint;
- a two-minute invented token validity interval;
- no actual identity, execution, retention, split, or scientific authority;
- mode `0600` external publication; and
- one shared terminal event destination.

Adversarial controls reject:

- contract, schema, decision, receipt, run, credential, key, or claim drift;
- payload tampering even when the outer content digest is recomputed;
- an incorrect key or an actual decision/envelope class;
- missing, repository-internal, symbolic-link, and existing destinations;
- overwrite, duplicate consume, and consume-versus-revoke races;
- actor substitution and stale or expired transitions;
- lifecycle effects that grant activation, execution, retention, or split
  authority; and
- injected fsync failure, with no temporary or unverified destination left
  behind.

The concurrency control submits eight consumption attempts against one
persisted invented token. Exactly one succeeds. A separate two-way control
submits consume and revoke against the same shared marker. Exactly one succeeds.

## Validation

```shell
python3 -m unittest tests.test_development_authenticated_activation -v
python3 -m unittest tests.test_cli tests.test_observer_surface_protocol -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
python3 -m compileall -q src scripts tests
git diff --check
```

Validation must preserve the exact three live blockers, prove that every
dataset split remains unconsumed, leave no repository-local runtime artifact,
and expose no actual receipt issuer, credential adapter, decision issuer, pilot
executor, or result-retention operation.

## Risks

- HMAC with a public test key authenticates no identity and provides no
  production security. Its value here is deterministic integrity-interface
  conformance only.
- Hard-link no-clobber behavior is a local-filesystem result. It is not a
  distributed lock, consensus protocol, or network-filesystem guarantee.
- A process or host crash after durable publication but before caller receipt
  delivery can produce an ambiguous caller outcome; the shared marker remains
  the source of truth.
- Removing an unverified publication after directory-fsync failure is a
  best-effort cleanup path, not proof that all storage devices honor fsync
  identically.
- Wall-clock freshness still depends on clock integrity and an explicit skew
  policy absent from this local conformance slice.
- A digest proves byte equality, not intent, scientific validity, or permission
  to execute.
- Successful invented persistence can be misdescribed as real authorization
  unless the public-key and no-authority labels remain visible.

## Stop condition and next gate

Stop when all three B0.20 schemas and the contract are frozen, exact bindings
validate, deterministic HMAC and tamper controls pass, external publication is
mode-limited and no-clobber, crash cleanup passes, concurrent terminal claims
admit exactly one winner, repository and full tests pass, and every dataset
split remains unconsumed.

B0.20 closes only
`prospective_authenticated_activation_decision_persistence_and_single_use_authorization_conformance_not_implemented`.
The live operational blockers remain:

1. `run_bound_preflight_receipt_not_issued`;
2. `execution_authorization_not_granted`; and
3. `result_retention_not_authorized`.

B0.21 is the realized successor. It records one atomic invented start claim,
then preserves an authority-blocked failure and no-result disposition without
exposing an actual pilot command or claiming distributed atomicity. Any move to
real identity, receipt issuance, execution, result retention, or split
consumption remains a separate explicit authorization gate. See the
[B0.21 activation-transaction coordinator conformance](b0-21-development-activation-transaction-conformance.md).
