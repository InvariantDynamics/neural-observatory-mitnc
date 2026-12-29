# Next Gate: Operational Authorization Decision

**Status:** B0.22 workflow design implemented; ten human decisions required

**Evidence class:** No new evidence authorized

**Execution authority:** `NONE`

## Current state

B0.1 through B0.22 now define and test the development-only synthetic method,
its controls, the planned complete-pilot topology, external invented result and
activation persistence, and an ordered authority-blocked transaction failure
path. B0.21 remains conformance-only: it starts no execution, produces no
result, consumes no dataset split, and grants no authority.

B0.22 now freezes the prospective operational-decision schema and emits a typed
`DECISION_REQUIRED` readiness assessment. It does not name people, select an
identity provider, approve seeds or an output root, accept a signed decision,
or grant authority.

The schema explicitly carries the named runner, approval-evidence verifier,
external evidence destination, and—only for an approved decision—the exact
run-bound receipt digest and affirmative runner/verifier checks. These are
representational requirements only; none has a value or operational effect.

The `operational-authorization-readiness` CLI command renders the typed
assessment as deterministic JSON. It accepts no operational arguments, writes
nothing, and keeps every identity, scope, receipt, approval, and execution field
unresolved or false.

Three operational blockers remain:

1. `run_bound_preflight_receipt_not_issued`;
2. `execution_authorization_not_granted`; and
3. `result_retention_not_authorized`.

## Decisions required before another operational implementation slice

The next step is human completion of the B0.22 design fields, not another
invented activation layer or a pilot run.

That review must name:

1. issuer, revoker, and runner subjects;
2. the identity provider and approval-evidence verifier;
3. exact development seeds and external output root;
4. the abort runbook and incident destination;
5. the external evidence-package destination; and
6. separate execution and result-retention decisions.

## Boundary

Until those decisions are supplied and separately approved, do not add a pilot
command, identity adapter, actual receipt issuer, execution coordinator,
result-retention operation, retry path, or split-consumption transition. Do not
treat the B0.21 journal as actual token consumption, distributed atomicity,
scientific evidence, or permission to run.

## Stop condition

Stop with the pilot closed. A future identity/decision-verifier slice may be
opened only after the ten B0.22 decision fields are supplied. Receipt issuance,
execution, retention, and split consumption remain later independent gates.
