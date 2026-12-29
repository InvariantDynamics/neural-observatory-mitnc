# Protocol Registry

This directory contains claim-bearing experiment contracts, not experiment
results.

## B0.1

- `b0/split-manifest-v0.1.json` reserves disjoint development, calibration,
  primary, and replication seed families without generating them.
- `b0/observer-surface-protocol-v0.1.json` freezes the first synthetic-oracle
  hypothesis, observer degradations, structural measurements, simple baselines,
  split policy, abstention behavior, and synthetic-only claim ceiling.
- `schemas/` contains the closed JSON Schema representations of those records.

The Python validator in `src/neural_observatory/protocols.py` adds semantic
checks that JSON Schema alone cannot express, including cross-split seed
disjointness, one-shot authorization rules, baseline coverage, exact
degradation coverage, source-file digest binding, and claim-ceiling enforcement.

The B0.1 files do not authorize data generation, threshold selection, primary
evaluation, replication evaluation, neural-data access, or intervention.

## B0.2

- `b0/development-execution-v0.1.json` separately authorizes deterministic,
  in-memory generation for listed development seeds only. It does not alter the
  frozen B0.1 protocol or split manifest.
- `schemas/development-execution-v0.1.schema.json` closes the authority,
  exact generator parameters, payload, control, and evidence-policy fields.
- `schemas/generation-receipt-v0.1.schema.json` permits digest-only metadata;
  raw states, targets, observations, and matrices are excluded.

B0.2 explicitly refuses calibration, primary, and replication roles. It grants
no metric fitting, threshold selection, scientific result, neural-data access,
decoder claim, or intervention authority. Receipt writes are revalidated
against the current bound artifact bytes, development partition, expected
artifact counts, and evidence policy before an outside-repository file is
created.

## B0.3

- `b0/metric-provider-adapter-v0.1.json` binds the BCI adapter to the exact
  authoritative Neural Geometry formal-metric revision, implementation digest,
  protocol digest, and live B0.2 execution contract.
- `schemas/metric-provider-adapter-v0.1.schema.json` closes the provider,
  mapping, authority, report, and evidence-policy fields.

B0.3 may validate provider identity and adapt a complete, externally validated,
in-memory report into an aggregate-only result. It does not execute the
provider. `PS_v1` and `LGD_v1` map to two BCI diagnostics;
`distinguishability_collapse_rate` has no canonical provider mapping and must
abstain. Any provider, report, or lineage failure abstains all diagnostics.
B0.3 is adapter-conformance evidence only and grants no scientific claim
authority.

## B0.4

- `b0/distinguishability-collapse-v0.1.json` freezes the BCI-owned estimator,
  applicability boundary, execution authority, output policy, and abstentions.
- `schemas/distinguishability-collapse-v0.1.schema.json` closes the bindings,
  metric definition, authority, result, and evidence policies.

B0.4 measures the fraction of squared task-projection sensitivity in the
declared observer kernel. It accepts only complete, exact B0.2 development
surfaces with static, linear, noiseless observers and complete orthonormal
kernel bases. It grants no fitting, threshold selection, decoder comparison,
reserved-split scoring, or scientific claim authority. B0.3 still abstains for
this diagnostic until a future contract explicitly composes both results.

## B0.5

- `b0/development-measurement-baselines-v0.1.json` freezes the equations,
  authority, inputs, outputs, and failure behavior for the three simple
  measurement baselines named in B0.1.
- `schemas/development-measurement-baselines-v0.1.schema.json` closes the
  bindings, estimator definitions, authority, output, and evidence policies.

B0.5 measures transient development observations in memory after validating
the complete B0.2 surface digest. It computes a bounded declared-noise signal
fraction, covariance effective rank, and deterministic random-projection
reconstruction error. It performs no fitting, target access, decoder access,
structural metric comparison, threshold selection, or reserved-split scoring.
Its aggregate package contains no observation matrix or claim authority.

## B0.6

- `b0/development-pilot-preregistration-v0.1.json` binds the exact B0.1 through
  B0.5 artifacts and freezes the future development measurement bundle,
  decoder pilot, incremental-prediction estimand, controls, leakage rules,
  split policy, and evidence ceiling.
- `schemas/development-pilot-preregistration-v0.1.schema.json` closes every
  preregistered design and authority field.

B0.6 is contract-only. It authorizes validation and inspection of the frozen
design, but no provider execution, measurement-bundle composition, decoder or
meta-model fitting, outcome computation, result retention, threshold selection,
or split scoring. B0.7 binds the exact B0.6 bytes for one narrower conformance
sentinel only; a later complete-pilot execution contract is still required.
Calibration, primary, and replication remain unconsumed.

## B0.7

- `b0/development-harness-conformance-v0.1.json` binds the exact B0.6, B0.2,
  B0.4, and B0.5 artifacts and authorizes one fixed ephemeral development
  sentinel only.
- `schemas/development-harness-conformance-v0.1.schema.json` closes the exact
  seed, artifact, temporal blocks, numerical methods, controls, authority,
  output policy, and evidence ceiling.

B0.7 implements training-block baselines, eligible B0.4 measurement,
deterministic ridge and causal Kalman decoder sentinels, shifted-target and
randomized-observer controls, and aggregate-only serialization for seed `1101`
and channel loss `0.5`. Provider metrics must abstain. No complete development
pilot, incremental-prediction meta-model, threshold, retained result, or
reserved-split access is authorized.

## B0.8

- `b0/development-provider-bridge-v0.1.json` binds the exact B0.3, B0.6, and
  B0.7 bytes and authorizes one fixed training-block provider sentinel.
- `schemas/development-provider-bridge-v0.1.schema.json` closes the provider
  identity, training support, formal input semantics, authority, output, and
  evidence policies.

B0.8 reads the Neural Geometry implementation and protocol from the exact Git
revision frozen in B0.3, verifies their hashes, and executes them in a temporary
isolated package. It builds all 1,128 unordered distance pairs from training
indices `[0,48)` for seed `1101` and channel loss `0.5`, validates the complete
provider report, and adapts `PS_v1` and `LGD_v1` through unchanged B0.3 logic.
The report and calculation inputs remain in memory. Topology and guidance are
explicit non-scientific conformance controls, and distinguishability collapse
remains separately owned by B0.4. No bundle composition, full pilot,
meta-model, persistence, scientific claim, or reserved-split access is
authorized.

## B0.9

- `b0/development-measurement-bundle-v0.1.json` binds the exact B0.4 through
  B0.8 component contracts and authorizes one fixed aggregate composition
  sentinel.
- `schemas/development-measurement-bundle-v0.1.schema.json` closes the scope,
  join keys, feature mappings, outcome and control mappings, atomic failure
  behavior, authority, output, and evidence policies.

B0.9 composes two records for seed `1101`, channel loss `0.5`: one ridge row
and one Kalman row. Each row carries the same three B0.5 baseline features and
three structural features, plus its B0.7 held-out decoder loss, shifted-target
control loss, and randomized-observer control loss. The composition validates
source, artifact, training-block, status, direction, unit, family, and
duplicate-key constraints. Any invalid component abstains the whole bundle
without partial rows. No component value is recomputed or normalized, no
result is persisted, and no other artifact, seed, meta-model, reserved split,
or scientific claim is authorized.

## B0.10

- `b0/development-degradation-matrix-v0.1.json` binds the exact B0.1 and B0.4
  through B0.9 artifacts and authorizes one fixed all-degradation composition
  sentinel.
- `schemas/development-degradation-matrix-v0.1.schema.json` closes the exact
  artifact manifest, reuse rules, row contract, missingness policy, eligibility
  expectations, authority, output policy, and evidence ceiling.

B0.10 runs only seed `1101` over the 22 B0.1 degradation artifacts. The five
degradation families contain 5, 5, 4, 4, and 4 levels respectively; the older
28-artifact whole-surface count also includes one undegraded control and five
matched randomized-observer controls, which are not analysis rows. Two decoder
families produce 44 aggregate rows. Projection-shadow fidelity and local
geodesic distortion are required on all rows. Distinguishability collapse is
eligible on eight artifacts and 16 rows; its 28 unsupported row-features remain
present as explicit null-valued abstentions. Baseline abstention removes both
decoder rows for an artifact, decoder/control abstention removes only its row,
and provider, manifest, lineage, or duplicate failure invalidates the matrix
without records. No imputation, combined structural model, cross-seed fold,
incremental-prediction estimand, persistence, or scientific claim is
authorized. The channel-loss `0.5` subset must match B0.9 exactly.

## B0.11

- `b0/development-seed-fold-conformance-v0.1.json` binds the exact split,
  B0.6 preregistration, and B0.10 matrix contract while authorizing two
  metadata-only development surfaces.
- `schemas/development-seed-fold-conformance-v0.1.schema.json` closes the seed
  scope, value-free row manifest, fold isolation, eligibility, permutation,
  authority, output, and evidence policies.

B0.11 accepts only canonical 96-step B0.2 surfaces for seeds `1101` and `1102`.
It derives 88 row manifests containing lineage, artifact condition, decoder
family, and preregistered metric eligibility—never feature values or outcomes.
For three structural metrics, two decoders, and two held-out seeds it emits 12
fold manifests with disjoint training/holdout keys and matched eligible
condition sets. It also resolves six nonidentity B0.6 cyclic seed mappings over
the full 12-seed development roster without permuting a value. The successful
conformance status is required to carry
`INSUFFICIENT_TRAINING_SEEDS_FOR_ESTIMAND`: one training seed is available per
fold, while B0.6 requires eleven. Provider execution, decoder scoring,
meta-model fitting, fold loss, estimand, retention, and all reserved splits
remain forbidden.

## B0.12

- `b0/development-numeric-operator-conformance-v0.1.json` binds the exact
  B0.6 preregistration and B0.11 fold contract while authorizing only invented
  aggregate fixtures.
- `schemas/development-numeric-operator-conformance-v0.1.schema.json` closes
  the top-level record and binding shape; the semantic validator freezes the
  complete canonical contract and its live upstream bytes.

B0.12 implements the future meta-model numeric primitives on six invented
metric/decoder cases. M0 and M1 use identical ordered fixture rows, feature
means and population scales come from training rows only, a constant baseline
is retained with scale one, and ridge uses an unpenalized intercept with fixed
`alpha=0.000001`. Mutating every probe feature and response must leave training
statistics and coefficients unchanged. All six parameter and forward-probe
prediction vectors must match independently frozen NumPy 2.3.5 references
within absolute tolerance `1e-10`; NumPy is not a runtime dependency. Probe
predictions are not scored.
The public in-memory sentinel contains identities, counts, booleans, and
digests only. It generates no development surface, reads no B0.10 feature or
outcome value, executes no seed-permuted feature control, computes no fold loss
or estimand, retains no result, and grants no scientific claim authority.

## B0.13

- `b0/development-pilot-execution-plan-v0.1.json` binds the exact split,
  preregistration, degradation-matrix, seed-fold, and numeric-operator
  contracts while freezing the complete future development topology.
- `schemas/development-pilot-execution-plan-v0.1.schema.json` closes every plan,
  control, result, activation, authority, and evidence-policy section.

B0.13 derives a nominal 12-seed, 528-row surface with six metric/decoder
comparisons and 72 leave-one-seed-out folds. It freezes stage order, canonical
row order, metric-specific eligibility counts, M0/M1 identity, training-seed
scaling, permutation-control failure behavior, and the required contents of a
future external aggregate result package. The activation gate is closed: the
full-roster permutation conflicts with the held-out-seed fitting prohibition,
and the multi-seed runner, result schema/writer, runtime-capacity preflight,
authorization receipt, and retention authority do not exist. Validation
generates no surface, materializes no feature value, computes no loss or
estimand, consumes no split, writes no result, and grants no scientific claim
authority.

## B0.14

- `b0/development-pilot-permutation-amendment-v0.1.json` binds the exact B0.6,
  B0.11, and B0.13 bytes while prospectively replacing only the future numeric
  destructive-control mapping.
- `schemas/development-pilot-permutation-amendment-v0.1.schema.json` freezes
  the conflict, algorithm, invariants, rejected alternatives, activation
  effect, authority, output policy, and evidence ceiling.

B0.14 retains the B0.11 full-roster bijection as metadata-conformance history,
not an executable numeric control. It derives 72 deterministic fold-local
seed-ID manifests: the 11 training seeds form a cyclic derangement bijection,
and the held-out target receives its feature from one deterministic training
seed. Every target association is broken, the held-out seed is never a source,
and the full mapping intentionally contains 11 unique sources rather than being
a 12-seed bijection. This is an association-break diagnostic, not an exact
permutation test; p-values and randomization inference are forbidden.
Validation reads or materializes no feature value, computes no loss or
estimand, consumes no split, writes no result, and opens no execution or
retention gate. Five B0.13 activation blockers remain.

## B0.15

- `b0/development-result-package-conformance-v0.1.json` binds the exact B0.13
  execution plan, B0.14 association-break amendment, and aggregate package
  schema while authorizing only one invented conformance fixture.
- `schemas/development-result-package-conformance-v0.1.schema.json` freezes
  the writer, authority, activation, output, and evidence policies.
- `schemas/development-pilot-result-package-v0.1.schema.json` closes the future
  aggregate package shape and its 12-seed, 72-fold, six-estimand cardinality.

B0.15 validates exact contract digests, ordered lineage, status-dependent
losses, recomputed differences and estimands, exact B0.14 mapping digests,
preserved failures and counterevidence, denied payloads, and the no-claim
ceiling. Its deterministic fixture contains invented aggregate values only.
The atomic writer publishes only that fixture to an existing non-symlink
directory outside the repository, refuses overwrite, uses a mode-`0600`
same-directory temporary file and hard-link publication, fsyncs file and
directory state, and verifies the published digest. A real development-run
package cannot use fixture receipts and cannot be written under B0.15.

No surface, provider, decoder, meta-model, development loss, or real estimand is
executed. Every split is unconsumed; the multi-seed runner, runtime preflight,
execution authorization, and development-result retention gates remain closed.

## B0.16

- `b0/development-multi-seed-matrix-runner-conformance-v0.1.json` binds the
  exact B0.10, B0.13, B0.15, and split-manifest bytes while authorizing only
  invented full-roster orchestration and B0.10 seed-1101 equivalence.
- `schemas/development-multi-seed-matrix-runner-conformance-v0.1.schema.json`
  freezes the runner scope, invented fixture, equivalence rule, atomic failure
  policy, activation effect, authority, output policy, and evidence ceiling.

B0.16 composes 12 deterministic invented seed summaries in exact ascending
order. Each summary contains only seed ID, status, nominal counts, and invented
digests. Builder exceptions, duplicate or unexpected seeds, bad order, status
or count drift, and malformed digests abort before a partial tuple is returned.

Exact numeric equivalence remains limited to B0.10's existing seed `1101`
sentinel. Direct B0.10 and runner-adapter executions must yield identical full
result mappings and SHA-256 digests, but B0.16 emits only their aggregate
summary and digests. Seeds `1102` through `1112` are not executed; no fold,
estimand, result package, or execution command is produced. Every split remains
unconsumed, and runtime preflight, execution authorization, and actual-result
retention remain closed.

## B0.17

- `b0/development-runtime-preflight-conformance-v0.1.json` binds the exact
  B0.3, B0.8, B0.13, B0.15, and B0.16 artifacts plus the receipt schema.
- `schemas/development-runtime-preflight-conformance-v0.1.schema.json` freezes
  source, runtime, provider, capacity, output-root, activation, authority, and
  evidence policies.
- `schemas/development-runtime-preflight-receipt-v0.1.schema.json` closes the
  ephemeral receipt shape and preserves its non-run-bound status.

B0.17 reads source Git identity with optional locks disabled, runtime and
physical-capacity metadata, exact pinned-provider Git objects, and metadata for
one caller-supplied existing external directory. It verifies topology-derived
conservative memory and free-byte guardrails and requires the directory stat
fingerprint to remain unchanged. Missing, file, symlink, and repository-local
roots are rejected without creation.

The provider is verified but not executed. Atomic publication is recorded as
`NOT_PROBED_READ_ONLY`; no file, directory, or retained receipt is created.
The receipt schema fixes the exact ordered 13-check roster, and semantic
validation rejects recomputed-digest receipts whose nested provider, capacity,
output, check-status, or blocker fields disagree.
Passing conformance is not a benchmark, completion guarantee, clean-revision
receipt, run-bound receipt, or pilot authorization. Every split remains
unconsumed. A run-bound preflight receipt, execution authorization, and
development-result retention authority remain closed.

## B0.18

- `b0/development-pilot-activation-receipt-conformance-v0.1.json` binds the
  exact B0.3, B0.13, B0.15, B0.16, and B0.17 artifacts plus the activation
  request and decision schemas.
- `schemas/development-pilot-activation-receipt-conformance-v0.1.schema.json`
  freezes the invented-only conformance contract and its authority ceiling.
- `schemas/development-pilot-activation-request-v0.1.schema.json` closes the
  prospective requester-owned object shape.
- `schemas/development-pilot-activation-decision-v0.1.schema.json` closes the
  separate prospective decision object and exact-request acknowledgement.

B0.18 constructs one deterministic invented, non-submittable request and one
invented, non-issued decision in memory. Semantic validation rejects the
future actual request and decision classes even though their prospective shapes
are present in the schemas for review. The decision binds the canonical digest
of the complete request envelope plus the same run and output-root identity.

No actual request is submitted, no decision is issued or persisted, and no
cryptographic operator-identity assurance is claimed. The aggregate
conformance result contains digests and status flags only. It embeds no request,
decision, neural payload, feature, prediction, or model parameter and is not
written. A future retention grant must remain aggregate-only, atomic,
no-clobber, and preserve failures and counterevidence for adjudication, but
B0.18 grants no such authority.

B0.18 closes only the prospective request/decision schema implementation
prerequisite. A run-bound preflight receipt, execution authorization, and
development-result retention authority remain closed, every split remains
unconsumed, and no complete-pilot command exists.

## B0.19

- `b0/development-run-bound-preflight-lifecycle-conformance-v0.1.json` binds
  exact B0.3, B0.13, B0.17, and B0.18 artifacts plus both B0.19 lifecycle
  schemas.
- `schemas/development-run-bound-preflight-lifecycle-conformance-v0.1.schema.json`
  freezes the invented-only contract, freshness policy, state machine, and
  authority ceiling.
- `schemas/development-run-bound-preflight-receipt-v0.1.schema.json` closes the
  prospective immutable receipt envelope.
- `schemas/development-run-bound-preflight-lifecycle-event-v0.1.schema.json`
  closes invented `CONSUMED`, `REVOKED`, and `EXPIRED` event shapes.

B0.19 constructs one deterministic invented receipt bound to an invented run,
zero source revision, exact provider and upstream digests, base-preflight
identity, output-root path/device/inode, and a fixed five-minute UTC validity
interval. Semantic validation rejects the prospective actual receipt class.

The in-memory lifecycle evaluates `NOT_YET_VALID`, `ISSUED`, and `EXPIRED`
freshness states and permits one terminal `CONSUMED`, `REVOKED`, or `EXPIRED`
transition. A mutex plus compare-state check admits exactly one concurrent
invented receipt-token consumer. This is process-local conformance only, not a
durable or distributed atomicity result.

Receipt-token consumption never means dataset-split consumption. No actual
receipt is issued or persisted, no operator is authenticated, no activation
request or decision is issued, and no execution or retention authority is
granted. All three operational blockers remain, every dataset split remains
unconsumed, and no complete-pilot command exists.

## B0.20

- `b0/development-authenticated-activation-decision-conformance-v0.1.json`
  binds exact B0.18 and B0.19 activation, decision, receipt, and result-package
  surfaces plus all B0.20 schemas.
- `schemas/development-authenticated-activation-decision-conformance-v0.1.schema.json`
  closes the invented authentication, persistence, lifecycle, and authority
  policy.
- `schemas/development-authenticated-activation-decision-envelope-v0.1.schema.json`
  closes the exact invented HMAC envelope.
- `schemas/development-authenticated-activation-decision-lifecycle-event-v0.1.schema.json`
  closes persistent invented `CONSUMED` and `REVOKED` terminal event shapes.

B0.20 constructs one deterministic envelope around the exact non-effective
B0.18 decision digest and non-issued B0.19 receipt digest. HMAC-SHA256 uses a
public invented key explicitly labeled as non-secret; this tests integrity
plumbing only and provides no identity assurance, non-repudiation, or
production security.

The exact invented envelope can be published only to an existing external
temporary directory using a mode-0600, same-directory temporary-file fsync,
hard-link no-clobber, directory-fsync, and read-back verification path.
Consumption and revocation compete for one shared terminal-event filename, so
only one durable terminal claim can succeed. Injected crash, tamper, wrong-key,
overwrite, expiry, and concurrency controls fail closed.

Invented token consumption never means dataset-split consumption. No actual
credential, receipt, activation decision, execution authority, retention grant,
pilot run, or development result is created. All three live operational
blockers remain and every dataset split remains unconsumed.

## B0.21

- `b0/development-activation-transaction-coordinator-conformance-v0.1.json`
  binds the exact B0.19 receipt, B0.20 envelope, B0.15 result shape, and all
  B0.21 schemas.
- `schemas/development-activation-transaction-coordinator-conformance-v0.1.schema.json`
  closes the coordinator, persistence, authority, and evidence policies.
- `schemas/development-activation-transaction-v0.1.schema.json` closes the
  invented transaction and its exact receipt/envelope lineage.
- `schemas/development-activation-transaction-event-v0.1.schema.json` closes
  the ordered start, failure, and retention-disposition event shapes.

B0.21 persists only an invented transaction plus three fixed-name events in an
external temporary directory. The atomic start record combines two invented
conformance-consumption records with `execution_start_recorded=true` and
`actual_execution_started=false`. The ordered successor records preserve
`AUTHORITY_BLOCKED_BEFORE_EXECUTION` and `NO_RESULT_NOT_RETAINED`.

All records use mode-0600 same-directory fsync and hard-link no-clobber
publication with read-back verification. The behavior is local-filesystem
conformance, not distributed atomicity. No actual receipt or token is consumed,
no execution begins, no result exists or is retained, all three blockers remain,
and every dataset split remains unconsumed.

## B0.22

- `b0/development-operational-authorization-workflow-design-v0.1.json` binds
  the B0.21 transaction contract, B0.13 execution plan, B0.17 preflight, frozen
  split manifest, result-package shape, and both B0.22 schemas.
- `schemas/development-operational-authorization-workflow-design-v0.1.schema.json`
  closes the workflow design, current readiness gaps, authority, and evidence
  ceiling.
- `schemas/development-operational-authorization-decision-v0.1.schema.json`
  closes the prospective external decision record shape. Schema validity is
  explicitly not authority.

B0.22 defines the fields required for a future signed operational decision:
named issuer/revoker/runner roles, fresh phishing-resistant authentication
evidence, an identified approval-evidence verifier, exact development seeds and
output-root identity, separate execution and retention approvals, an exact
run-bound receipt digest for `APPROVED`, abort/incident handling, and an
identified external evidence-package destination. No decision record is stored
in Git or accepted by the software.

The deterministic readiness report remains `DECISION_REQUIRED`, with ten human
choices unresolved and the run-bound-receipt, execution, and retention blockers
open. The read-only `operational-authorization-readiness` CLI command emits that
payload-free report to standard output and accepts no operational inputs. The
module has no identity, credential, signature, persistence, receipt, pilot,
result, or dataset operation.

- `b0/b0-22-mc-maze-small-ten-decision-sign-off-checklist-v0.1.json` is the
  owner-facing MC_Maze_Small sign-off packet: exactly ten named decisions
  `D1`-`D10` mapped to the B0.22 contract and prospective decision schema,
  current status `DECISION_REQUIRED` with every authorization flag false, no
  dataset split consumed, and E0 only. Its `content_sha256` is the SHA-256 of
  the canonical JSON excluding that field. It also records the future
  metadata-only flow of `OSTERTomographyReceipt` summaries through
  `observer-frame-system` into InvariantComputer's `neural-atlas-bundle.v1`
  with no schema changes, ceiling `E1`, and `NO_AUTHORITY`. The checklist is
  documentation/readiness only and grants no authority; its companion narrative
  is `docs/plans/b0-22-mc-maze-small-ten-decision-sign-off-checklist.md`.

## B0.D1

- `b0/bci-dataset-manifest-v0.1.json` binds nine public source candidates and
  26 acquired asset records to exact versions, paths, sizes, digests, licenses,
  tasks, modalities, split roles, and a sealed outside-Git acquisition receipt.
- `schemas/bci-dataset-manifest-v0.1.schema.json` closes the source, subject,
  session, preprocessing, channel-roster, asset, storage, authority, and
  evidence-policy fields.

B0.D1 is metadata-only and parallel to the synthetic implementation sequence.
Every asset remains unopened, unconsumed, and unauthorized for analysis. The
channel rosters remain explicitly unresolved, the human EEG candidate contains
no participant identifiers, and FALCON M2/H1 remain deferred. Local binding
validation reads only the acquisition receipt JSON; it does not inspect neural
payloads. A separate preregistration and task-level authorization are required
before any source payload can be opened.
