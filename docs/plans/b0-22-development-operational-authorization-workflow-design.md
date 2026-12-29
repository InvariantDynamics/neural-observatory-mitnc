# B0.22 Development Operational-Authorization Workflow Design

## Goal

Freeze the typed decision surface required before any real complete-development
pilot can be authorized. B0.22 converts the post-B0.21 human review questions
into exact roles, identity evidence, run scope, approval separation, failure
handling, evidence-package requirements, and a deterministic readiness report.

The measured object is decision completeness:

```text
named issuer + distinct revoker + named runner
                    |
fresh phishing-resistant identity evidence
                    |
exact commit + development seeds + external output root
                    |
separate execution and retention decisions
                    |
abort / incident / ambiguous-commit policy
                    |
external evidence-package destination
                    v
          prospective signed decision
```

The current result stops at `DECISION_REQUIRED`.

## Boundary and non-goals

B0.22 commits one workflow-design contract and two schemas. It loads the design
and emits an in-memory negative readiness assessment. The read-only
`operational-authorization-readiness` CLI command serializes that same typed
assessment to deterministic JSON on standard output.

This slice does not:

- name or authenticate an issuer, revoker, or runner;
- select or connect an identity provider;
- accept credentials, tokens, signatures, or approval evidence;
- construct, sign, persist, accept, revoke, or execute a decision record;
- issue or consume a run-bound preflight receipt;
- approve a development seed or external output root;
- expose or run a complete-development-pilot command;
- generate, open, measure, write, retain, or interpret a result;
- consume any dataset split; or
- provide scientific, neuroscience, BCI, clinical, OFS-general, or
  cross-domain evidence.

The readiness command accepts no subject, identity-provider, output-root,
decision, receipt, or authorization argument. Its output contains only the
frozen contract identity, negative readiness flags, unresolved-decision names,
the three blockers, split-consumption flags, evidence ceiling, and a content
digest. It does not persist output.

A record matching the prospective decision schema is not authority. A future
implementation must independently verify identity, signature, scope, freshness,
revocation, and task-level approval before any operational effect.

## Assumptions

- B0.21 remains an invented local journal conformance result, not authority.
- The complete synthetic pilot remains the B0.13 plan; this design does not run
  it.
- Only the frozen `development` seed family may be considered. Calibration,
  primary, and replication remain excluded.
- Issuer and revoker must be distinct named humans. Self-approval and
  service-account self-authorization are prohibited.
- Phishing-resistant MFA with a fresh session no older than 900 seconds is the
  minimum identity assurance design requirement.
- Execution and result retention are separate decisions. Either may be denied.
- Automatic retry, failure resume, partial-result promotion, and threshold
  relaxation remain prohibited.
- Decision and evidence records belong in a controlled external store outside
  Git.

## Frozen contract surface

`protocols/b0/development-operational-authorization-workflow-design-v0.1.json`
binds exact bytes for:

- the B0.21 activation-transaction contract;
- the B0.13 execution-plan contract;
- the B0.17 runtime-preflight contract;
- the B0.1 split manifest;
- the B0.15 result-package schema; and
- both B0.22 schemas.

The prospective decision schema requires:

- decision status and validity interval;
- issuer identity, session, authentication-event, and approval-evidence
  digests;
- a distinct revoker and revocation channel;
- the exact named runner identity that a later execution gate must match;
- the selected approval-evidence verifier identity, version, and policy digest;
- exact repository commit, run ID, split-manifest digest, selected development
  seeds, and output-root device/inode identity;
- separate execution and retention decisions, with an approved decision bound
  to an exact run-bound preflight receipt digest;
- an approved abort runbook, incident destination, and
  `STOP_AND_RECONCILE_NO_RETRY` ambiguous-commit behavior;
- external evidence-package identity and storage destination; and
- explicit no-claim fields.

No decision record is committed or accepted by B0.22.

The schema coverage tests require every unresolved B0.22 human choice to have
an explicit field. This prevents a later decision record from silently omitting
the runner, verifier, evidence destination, or receipt binding while still
leaving all choices unresolved in the current frozen design.

## Evidence class and claim ceiling

The evidence class is
`E0_OPERATIONAL_AUTHORIZATION_WORKFLOW_DESIGN_ONLY`.

Passing B0.22 establishes only that the decision surface, readiness gaps, and
bound artifact identities are represented and validated locally. It provides
no operational or scientific evidence.

## Dataset, split, model, baseline, and control policy

No neural or synthetic payload is accessed. The candidate role is
`development`, but the approved seed list is empty. Development, calibration,
primary, and replication remain unconsumed. This workflow-design slice has no
model, predictive objective, metric, fit, threshold, or estimand.

Negative controls reject:

- contract, binding, authority, readiness, role, identity, scope, approval,
  failure-policy, or evidence-policy drift;
- an execution or retention flag set true in the frozen design;
- naming schema validity as authority;
- any approved seed, output root, identity adapter, or decision record in the
  repository;
- any credential, persistence, execution, pilot, or dataset API in the module;
- a prospective decision schema that cannot encode each unresolved human
  choice or that permits `APPROVED` without a receipt digest and affirmative
  runner/verifier checks; and
- any consumed split state.

## Current readiness gaps

Ten decisions remain unresolved:

1. issuer subject;
2. revoker subject;
3. runner subject;
4. identity provider;
5. approval-evidence verifier;
6. development seed scope;
7. external output root;
8. abort runbook;
9. incident destination; and
10. evidence-package destination.

Three operational blockers also remain:

1. `run_bound_preflight_receipt_not_issued`;
2. `execution_authorization_not_granted`; and
3. `result_retention_not_authorized`.

## Validation

```shell
python3 -m unittest tests.test_development_operational_authorization -v
python3 -m unittest tests.test_cli tests.test_observer_surface_protocol -v
PYTHONPATH=src python3 -m neural_observatory.cli operational-authorization-readiness
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
python3 -m compileall -q src scripts tests
git diff --check
```

## Risks

- A closed schema may be mistaken for an approval engine. B0.22 has no decision
  verifier or operational effect.
- Identity assurance depends on a future provider and verification adapter not
  selected here.
- A development-only authorization could still be scientifically mishandled;
  authorization is never evidence.
- External decision and evidence storage require access, immutability,
  revocation, and audit controls not implemented here.
- An ambiguous external write requires reconciliation; automatic retry can
  duplicate effects and remains prohibited.

## Stop condition and next gate

Stop when the exact design and schemas validate, the readiness assessment
remains `DECISION_REQUIRED`, every unresolved choice and blocker is visible,
all splits remain unconsumed, the module exposes no operational side effect,
and the full repository suite passes.

The next gate is human completion and approval of the ten named decisions. Only
after those values are supplied may a separately authorized slice design an
identity verifier and external decision-record verifier. Pilot execution,
receipt issuance, retention, and split consumption remain later independent
gates.
