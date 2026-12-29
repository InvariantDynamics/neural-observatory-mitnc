# B0.22 / MC_Maze_Small Ten-Decision Owner Sign-Off Checklist

**Status:** `DECISION_REQUIRED` — all authorization flags false — no dataset split consumed — **E0 only**

**Evidence class:** `E0_OPERATIONAL_AUTHORIZATION_WORKFLOW_DESIGN_ONLY`  
**Execution authority:** `WORKFLOW_DESIGN_ONLY_NO_OPERATIONAL_AUTHORITY`  
**Scientific claim authority:** `NONE`

**Machine-readable checklist:** `protocols/b0/b0-22-mc-maze-small-ten-decision-sign-off-checklist-v0.1.json`  
**Checklist content SHA-256:** `a92d0a6d74302b0a48126e211e2b353b46636944bbad9badd687a524350de1f7`

> This is an owner-facing sign-off packet, not an approval. It grants no identity, credential, preflight receipt, execution, result-retention, dataset-access, or scientific authority. The ten B0.22 decisions are all still open, the three operational blockers remain, and no MC_Maze_Small payload or dataset split has been consumed.

## Current state

| Field | Current value |
|---|---|
| B0.22 readiness status | `DECISION_REQUIRED` |
| Authorization flags | all false (`execution_authorized=false`, `retention_authorized=false`, `scope_approved=false`, `failure_policy_approved=false`, `evidence_package_policy_approved=false`) |
| Approved decision present | `false` (no decision record in Git) |
| Task-level authorization recorded | `false` |
| Approved development seeds | `[]` (allowed family `1101..1112`; no seed approved) |
| External output root | `UNRESOLVED_EXTERNAL_ABSOLUTE_PATH` |
| Dataset splits consumed | none — development, calibration, primary, replication all unconsumed |
| MC_Maze_Small payload state | `payload_opened=false`, `analysis_authorized=false` on every asset |
| Evidence stage | `E0` only |

### MC_Maze_Small metadata (read-only manifest binding)

- **Dataset:** `nlb-mc-maze-small` — DANDI:000140 @ `0.220113.0408` (`10.48324/dandi.000140/0.220113.0408`)
- **Title:** MC_Maze_Small: macaque primary motor and dorsal premotor cortex spiking activity during delayed reaching
- **Species / subject:** Macaca mulatta; 1 subject(s) `['Jenkins']`; 1 session(s) `['small']`
- **Task / modality:** delayed_center_out_reaching_with_maze_barriers; sorted_unit_spiking, behavioral_kinematics, NWB
- **License / access:** CC-BY-4.0 / OPEN
- **Analysis state:** `BLOCKED_PENDING_SEPARATE_PREREGISTRATION_AND_AUTHORIZATION`; intended stage `B2_SCALING_CANDIDATE`
- **Channel roster:** `UNINSPECTED_REQUIRED_BEFORE_ANALYSIS` (empty; must not be inferred)
- **Preprocessing:** `SOURCE_PROVIDED_UNINSPECTED` (`payload_parsed=False`)
- **Development/calibration asset (not opened):** `payloads/dandi/000140/0.220113.0408/sub-Jenkins/sub-Jenkins_ses-small_desc-train_behavior+ecephys.nwb` — 29207528 bytes, sha256 `dcaf3a524e2b2f65f163ee3b07789b8474bdfc6ca66098bc542ab93dff489884`, role `development_calibration`
- **Reserved test asset (permanently blocked):** `payloads/dandi/000140/0.220113.0408/sub-Jenkins/sub-Jenkins_ses-small_desc-test_ecephys.nwb` — 689312 bytes, sha256 `ca8a0bef5f189eafb9db1961d617e065cb461360718fde1c16a538922a6fa5fe`, role `reserved_test_no_analysis`
- **Read-only probe module:** `src/neural_observatory/mc_maze_small.py` (refuses any non-`development_calibration` asset)

## Bound B0.22 contract and schemas

| Artifact | Path | SHA-256 |
|---|---|---|
| B0.22 workflow design | `protocols/b0/development-operational-authorization-workflow-design-v0.1.json` | `090a6e7513160b31591288d2345272c3dc717f751996b737f27baffdcc04cb27` |
| B0.22 design canonical JSON | `protocols/b0/development-operational-authorization-workflow-design-v0.1.json` | `f70848b3b2f76900103f2b5367659023c604a8292dfab47af8f2756b4363505e` |
| B0.22 design schema | `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json` | `afd55feb02f4f0ad97b0aa63c3892f44c45e4f9a71ff66f37c481d6191c8bbf3` |
| B0.22 prospective decision schema | `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json` | `72adc3e06c94fd604411c1be68fdebe8f8e3f4d5a397140db592d4c619b311e2` |
| B0.D1 dataset manifest | `protocols/b0/bci-dataset-manifest-v0.1.json` | `1dde13cfd9f3def9618736b198bbd29c294f590db4eef5c30d7e9f6fb55e1984` |

## The ten decisions (D1–D10)

Each decision records the exact question, options/fields, recommended default, blocking consequence, and where it is recorded in the B0.22 contract and decision schema. All ten map one-to-one onto `current_gate.unresolved_decisions` in the B0.22 contract.

### D1 — `issuer_subject` (`issuer_subject_not_designated`)

**Question:** Who is the named human issuer authorized to issue the prospective B0.22 development operational-authorization decision for the MC_Maze_Small development path?

**Options / fields:**

- `role_policy.issuer_subject (currently UNRESOLVED_NAMED_HUMAN_REQUIRED)`
- `decision.issuer.subject_id (non-empty string; named human; service accounts forbidden)`
- `decision.issuer.identity_provider (non-empty string; must match D4)`
- `decision.issuer.assurance_level = PHISHING_RESISTANT_MFA_FRESH_SESSION (const)`
- `decision.issuer.session_id, authenticated_at_utc, authentication_event_sha256, approval_evidence_sha256`

**Recommended default:** UNRESOLVED_NAMED_HUMAN_REQUIRED — keep blocked and do not substitute a service account or shared identity; the owner must name a specific human issuer in the external controlled store before any decision record can be approved.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; approved_decision_present=false; task_level_authorization_recorded=false; execution_ready=false; no development pilot command exists and no dataset split can be consumed.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#role_policy.issuer_subject`
- B0.22 contract fields: `role_policy.issuer_subject`, `role_policy.issuer_and_revoker_must_be_distinct`, `role_policy.self_approval_authorized`, `role_policy.service_account_may_self_authorize`, `current_gate.unresolved_decisions[0]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/role_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/issuer`

### D2 — `revoker_subject` (`revoker_subject_not_designated`)

**Question:** Who is the named human revoker, distinct from the issuer, authorized to revoke the MC_Maze_Small development operational-authorization decision?

**Options / fields:**

- `role_policy.revoker_subject (currently UNRESOLVED_NAMED_HUMAN_REQUIRED)`
- `decision.revoker.subject_id (non-empty string; named human)`
- `decision.revoker.identity_provider (non-empty string; must match D4)`
- `decision.revoker.distinct_from_issuer = true (const)`
- `decision.revoker.revocation_channel_id (non-empty string; required by approval_policy.revocation_channel_required=true)`

**Recommended default:** UNRESOLVED_NAMED_HUMAN_REQUIRED — keep blocked; the revoker must be a second named human distinct from D1 with an explicit revocation channel.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; decision_effective=false; revocation_channel_required remains unsatisfied; no execution or retention authority can be granted.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#role_policy.revoker_subject`
- B0.22 contract fields: `role_policy.revoker_subject`, `role_policy.issuer_and_revoker_must_be_distinct`, `approval_policy.revocation_channel_required`, `current_gate.unresolved_decisions[1]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/role_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/revoker`

### D3 — `runner_subject` (`runner_subject_not_designated`)

**Question:** Who is the exact named runner identity that a later execution gate must authenticate and match before any MC_Maze_Small development pilot could run?

**Options / fields:**

- `role_policy.runner_subject (currently UNRESOLVED_NAMED_HUMAN_REQUIRED)`
- `decision.runner.subject_id (non-empty string)`
- `decision.runner.identity_provider (non-empty string; must match D4)`
- `decision.runner.execution_identity_must_match = true (const)`

**Recommended default:** UNRESOLVED_NAMED_HUMAN_REQUIRED — keep blocked; designate the exact running human identity, not a CI bot or shared account.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; no runner identity is frozen; execution_ready=false; no run-bound preflight receipt can be issued or checked against a runner.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#role_policy.runner_subject`
- B0.22 contract fields: `role_policy.runner_subject`, `role_policy.role_assignments_effective`, `current_gate.unresolved_decisions[2]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/role_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/runner`

### D4 — `identity_provider` (`identity_provider_not_selected`)

**Question:** Which identity provider and authentication mechanism will supply phishing-resistant MFA evidence no older than 900 seconds for issuer, revoker, and runner?

**Options / fields:**

- `identity_policy.identity_provider (currently UNRESOLVED)`
- `identity_policy.minimum_assurance = PHISHING_RESISTANT_MFA_FRESH_SESSION`
- `identity_policy.maximum_authentication_age_seconds = 900`
- `identity_policy.authentication_event_digest_required = true; session_identifier_required = true; approval_evidence_digest_required = true`
- `identity_policy.credential_material_allowed_in_git = false`
- `decision.{issuer,revoker,runner}.identity_provider and decision.issuer.assurance_level/session_id/authenticated_at_utc/authentication_event_sha256`

**Recommended default:** UNRESOLVED — keep blocked and do not select a provider in-repository; if the owner chooses to proceed, select an existing phishing-resistant IdP whose fresh-session assertion can be independently verified outside Git.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; identity_adapter_implemented=false and actual_identity_verified=false; the decision schema's phishing-resistant assurance cannot be satisfied; execution_ready=false.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#identity_policy.identity_provider`
- B0.22 contract fields: `identity_policy.identity_provider`, `identity_policy.minimum_assurance`, `identity_policy.maximum_authentication_age_seconds`, `identity_policy.authentication_event_digest_required`, `identity_policy.session_identifier_required`, `identity_policy.approval_evidence_digest_required`, `identity_policy.credential_material_allowed_in_git`, `identity_policy.identity_adapter_implemented`, `identity_policy.actual_identity_verified`, `current_gate.unresolved_decisions[3]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/identity_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/issuer/properties/identity_provider`

### D5 — `approval_evidence_verifier` (`approval_evidence_verifier_not_implemented`)

**Question:** Which approval-evidence verifier identity, version, and policy digest will verify the issuer's approval evidence before any operational effect?

**Options / fields:**

- `current_gate.unresolved_decisions[4] = approval_evidence_verifier_not_implemented`
- `decision.approval_evidence_verifier.verifier_id (non-empty string)`
- `decision.approval_evidence_verifier.verifier_version (non-empty string)`
- `decision.approval_evidence_verifier.verifier_policy_sha256 (64 lowercase hex)`
- `identity_policy.approval_evidence_digest_required = true; identity_policy.identity_adapter_implemented = false`

**Recommended default:** UNRESOLVED — keep blocked; no verifier is implemented, and schema validity must never be treated as approval-evidence verification.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; approval evidence cannot be verified; authority.approval_evidence_verified must remain false and no APPROVED decision can be effective.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#current_gate.unresolved_decisions[4]`
- B0.22 contract fields: `identity_policy.approval_evidence_digest_required`, `identity_policy.identity_adapter_implemented`, `current_gate.unresolved_decisions[4]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/identity_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/approval_evidence_verifier`

### D6 — `development_seed_scope` (`development_seed_scope_not_approved`)

**Question:** Which subset of the frozen development seed family 1101..1112 is approved for the MC_Maze_Small development path?

**Options / fields:**

- `scope_policy.allowed_development_seed_ids = [1101, 1102, 1103, 1104, 1105, 1106, 1107, 1108, 1109, 1110, 1111, 1112]`
- `scope_policy.approved_development_seed_ids (currently []; decision requires minItems 1, maxItems 12, unique items from 1101..1112)`
- `scope_policy.candidate_split_role = development`
- `scope_policy.calibration_access_authorized = false; primary_access_authorized = false; replication_access_authorized = false`
- `scope_policy.scope_approved (currently false)`
- `decision.scope.split_role = development (const); decision.scope.development_seed_ids`

**Recommended default:** Keep approved_development_seed_ids = [] until a separate frozen MC_Maze_Small preregistration exists; if the owner chooses to proceed, the minimal recommended first scope is [1101] only, never calibration/primary/replication.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; approved_development_seed_ids stays empty; development split remains unconsumed; no MC_Maze_Small pilot command exists.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#scope_policy.approved_development_seed_ids`
- B0.22 contract fields: `scope_policy.candidate_split_role`, `scope_policy.allowed_development_seed_ids`, `scope_policy.approved_development_seed_ids`, `scope_policy.scope_approved`, `current_gate.unresolved_decisions[5]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/scope_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/scope/properties/development_seed_ids`

### D7 — `external_output_root` (`external_output_root_not_designated`)

**Question:** Which existing external absolute output root (outside Git) will receive MC_Maze_Small development artifacts, and what are its device/inode identity values?

**Options / fields:**

- `scope_policy.output_root (currently UNRESOLVED_EXTERNAL_ABSOLUTE_PATH)`
- `scope_policy.output_root_identity_required = true`
- `scope_policy.run_id (currently UNRESOLVED)`
- `decision.scope.output_root (pattern ^/; absolute path outside Git)`
- `decision.scope.output_root_device (integer >= 0)`
- `decision.scope.output_root_inode (integer >= 1)`

**Recommended default:** UNRESOLVED_EXTERNAL_ABSOLUTE_PATH — keep blocked; if the owner proceeds, designate a dedicated absolute directory outside every repository (e.g. under the neural-observatory lab root), record its device/inode, and never use a repository-local path.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; output_root_designated=false; no run-bound preflight receipt or result package can target a valid external destination; development split remains unconsumed.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#scope_policy.output_root`
- B0.22 contract fields: `scope_policy.output_root`, `scope_policy.output_root_identity_required`, `scope_policy.run_id`, `current_gate.unresolved_decisions[6]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/scope_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/scope`

### D8 — `abort_runbook` (`abort_runbook_not_approved`)

**Question:** Which abort runbook (id and content digest) governs stopping and reconciling an MC_Maze_Small development run?

**Options / fields:**

- `failure_policy.abort_runbook_id (currently UNRESOLVED)`
- `failure_policy.abort_runbook_digest_required = true`
- `failure_policy.ambiguous_commit_action = STOP_AND_RECONCILE_NO_RETRY (const)`
- `failure_policy.resume_after_failure = false (const)`
- `decision.failure_policy.abort_runbook_id (non-empty string)`
- `decision.failure_policy.abort_runbook_sha256 (64 lowercase hex)`

**Recommended default:** UNRESOLVED — keep blocked; if the owner proceeds, name a reviewed abort runbook and bind its SHA-256; never enable automatic retry or partial-result promotion.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; failure_policy_approved=false; ambiguous-commit handling cannot be exercised and no execution is authorized.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#failure_policy.abort_runbook_id`
- B0.22 contract fields: `failure_policy.abort_runbook_id`, `failure_policy.abort_runbook_digest_required`, `failure_policy.ambiguous_commit_action`, `failure_policy.resume_after_failure`, `failure_policy.failure_policy_approved`, `current_gate.unresolved_decisions[7]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/failure_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/failure_policy/properties/abort_runbook_id`

### D9 — `incident_destination` (`incident_destination_not_designated`)

**Question:** Which controlled incident destination will receive MC_Maze_Small development incident reports if a run must stop or be reconciled?

**Options / fields:**

- `failure_policy.incident_destination_id (currently UNRESOLVED)`
- `failure_policy.ambiguous_commit_action = STOP_AND_RECONCILE_NO_RETRY`
- `decision.failure_policy.incident_destination_id (non-empty string)`

**Recommended default:** UNRESOLVED — keep blocked; if the owner proceeds, name a specific controlled incident destination outside the repository, not a personal inbox or unlogged channel.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; failure_policy_approved=false; no incident path exists and no execution is authorized.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#failure_policy.incident_destination_id`
- B0.22 contract fields: `failure_policy.incident_destination_id`, `failure_policy.ambiguous_commit_action`, `failure_policy.failure_policy_approved`, `current_gate.unresolved_decisions[8]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/failure_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/failure_policy/properties/incident_destination_id`

### D10 — `evidence_package_destination` (`evidence_package_destination_not_designated`)

**Question:** Which external controlled evidence-package destination and manifest identity will retain the aggregate metadata-only MC_Maze_Small development evidence after sign-off?

**Options / fields:**

- `evidence_package_policy.storage_destination (currently UNRESOLVED)`
- `evidence_package_policy.storage_class = EXTERNAL_CONTROLLED_STORE_OUTSIDE_GIT`
- `evidence_package_policy.raw_neural_payload_embedded = false; authorization_is_scientific_evidence = false; scientific_claim_ready = false`
- `evidence_package_policy.required_records = [SOURCE_AND_CONTRACT_DIGEST_MANIFEST, AUTHENTICATION_AND_APPROVAL_EVIDENCE_DIGESTS, RUN_BOUND_PREFLIGHT_RECEIPT_DIGEST, EXECUTION_EVENT_JOURNAL, FAILURE_AND_COUNTEREVIDENCE_RECORDS, RESULT_RETENTION_DISPOSITION, DATASET_SPLIT_CONSUMPTION_READBACK]`
- `decision.evidence_package.manifest_sha256; result_schema_sha256; storage_class = EXTERNAL_CONTROLLED_STORE_OUTSIDE_GIT (const); storage_destination_id (non-empty string); raw_neural_payload_embedded = false (const); scientific_claim_ready = false (const)`

**Recommended default:** UNRESOLVED — keep blocked; if the owner proceeds, designate a controlled external store outside Git that can preserve the seven required records; never embed raw neural payloads and never treat the evidence package as a scientific claim.

**Blocking consequence:** Readiness stays DECISION_REQUIRED; evidence_package_policy_approved=false; retention_authorized=false; result_retention_not_authorized remains an operational blocker.

**Recorded in:**

- B0.22 contract: `protocols/b0/development-operational-authorization-workflow-design-v0.1.json#evidence_package_policy.storage_destination`
- B0.22 contract fields: `evidence_package_policy.storage_destination`, `evidence_package_policy.storage_class`, `evidence_package_policy.required_records`, `evidence_package_policy.evidence_package_policy_approved`, `current_gate.unresolved_decisions[9]`
- Design schema: `protocols/schemas/development-operational-authorization-workflow-design-v0.1.schema.json#/properties/evidence_package_policy`
- Prospective decision schema: `protocols/schemas/development-operational-authorization-decision-v0.1.schema.json#/properties/evidence_package`

## Operational blockers after the ten decisions

Even after all ten decisions are supplied, these separate blockers remain open and no execution or retention is authorized by this checklist:

- `run_bound_preflight_receipt_not_issued`
- `execution_authorization_not_granted`
- `result_retention_not_authorized`

## Future flow contract (after sign-off only): neural-observatory → OFS → InvariantComputer

**Status:** `FUTURE_AFTER_OWNER_SIGN_OFF_ONLY_NOT_IMPLEMENTED_BY_THIS_PACKET`  
**Schema changes required:** `false`  
**OFS record type:** `OSTERTomographyReceipt`  
**Ceiling:** `E1`  
**Authority state:** `NO_AUTHORITY`

Once the owner signs off B0.22 and the separate execution prerequisites are satisfied, neural-observatory biological `OSTERTomographyReceipt` metadata summaries flow through `observer-frame-system` into InvariantComputer's `neural-atlas-bundle.v1` **without schema changes**.

| Stage | Repository | Contract |
|---|---|---|
| `producer` | `neural-observatory` | output=biological OSTERTomographyReceipt metadata summary; raw_payload_allowed=false; scientific_claim_ready=false |

| `governance_bridge` | `observer-frame-system` | record_type=OSTERTomographyReceipt; target_role=OBSERVATION_ARTIFACT; claim_rung_ceiling=E1; authority_state=NO_AUTHORITY |

| `consumer` | `invariantcomputer` | bundle_schema=neural-atlas-bundle.v1; authority_state=NO_AUTHORITY; execution_authorized=false; raw_payloads_included=false |

### OFS binding

- Adapter: `observer-frame-system` `observer_frame_system.adapters.neural_geometry` (family `neural-geometry-oster-cyclic`)
- Record type: `OSTERTomographyReceipt`; target role: `OBSERVATION_ARTIFACT`; contract state: `SOURCE_CONTRACT_PINNED`
- Claim-rung ceiling: `E1` (requests above E1 fail closed in `assert_claim_rung_within_ceiling`)
- Authority: `NO_AUTHORITY`; `schema_uri=null`; `schema_digest=null`
- Upstream pin: `https://github.com/InvariantDynamics/neural-geometry-mitnc@v0.1.0-mitnc#artifact_contracts.py`

### InvariantComputer `neural-atlas-bundle.v1` receipt fields

The bundle accepts 1 to 16 `neuralReceipts` entries, at most 1048576 bytes, with `schemaVersion=neural-atlas-bundle.v1`, `authorityState=NO_AUTHORITY`, `executionAuthorized=false`, and `rawPayloadsIncluded=false`. `OSTERTomographyReceipt` is capped at `E1`. Each receipt carries exactly these fields:

| Field | Type | Meaning | Constraints |
|---|---|---|---|
| `receiptId` | `string` | Unique receipt identifier within the neural-atlas-bundle.v1 neuralReceipts array; duplicates are rejected by InvariantComputer. | non-empty; unique within bundle |
| `recordType` | `string` | OFS/Neural Geometry record type; must be OSTERTomographyReceipt for this flow. | enum includes OSTERTomographyReceipt; ceiling E1 |
| `sourceRepository` | `string` | Repository that produced the receipt (neural-observatory for biological summaries). | non-empty text |
| `sourceRevision` | `string` | Commit/revision of the producing repository or pinned upstream binding. | non-empty text |
| `receiptSha256` | `string` | SHA-256 digest of the metadata-only receipt content. | 64 lowercase hex characters |
| `evidenceStage` | `string` | Claim rung asserted by this receipt; cannot exceed evidenceStageCeiling or the per-record-type ceiling. | E0, E1, or E2; OSTERTomographyReceipt <= E1 |
| `evidenceStageCeiling` | `string` | Maximum permitted claim rung for this record; E1 for OSTERTomographyReceipt. | E1 |
| `gateVerdict` | `string` | Typed verdict carried by the receipt. | one of confirmatory_pass, diagnostic_hold, eligible_for_next_surrogate_ablation, hold_mfkan_as_diagnostic_runner, abstain, valid_but_blocked |
| `summary` | `string` | Bounded metadata-only human-readable summary; no prompt text, raw activations, hidden states, logits, or weights. | non-empty; scanned for forbidden raw-payload markers |

The bundle also enforces a case-insensitive forbidden-marker scan over the serialized JSON: `prompt_text`, `.safetensors`, `raw_hidden_states`, `raw_logits`, `model_weights`.

## Boundary notes

- Once the ten B0.22 decisions are signed off and a separate execution prerequisite is satisfied, neural-observatory biological OSTERTomographyReceipt metadata summaries can flow through observer-frame-system into InvariantComputer's neural-atlas-bundle.v1 without schema changes.
- OSTERTomographyReceipt is capped at evidence stage E1 by both the OFS adapter claim-rung table and InvariantComputer's recordTypeCeilings.
- InvariantComputer import accepts no execution authority: authorityState must be NO_AUTHORITY, executionAuthorized must be false, and rawPayloadsIncluded must be false.
- No biological receipt has been produced or imported; all dataset payloads remain unopened and every split remains unconsumed.

## Validation

```shell
python3 -m unittest tests.test_development_operational_authorization tests.test_b0_22_mc_maze_small_sign_off_checklist -v
PYTHONPATH=src python3 -m neural_observatory.cli operational-authorization-readiness
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
git diff --check
```

The checklist JSON digest is `a92d0a6d74302b0a48126e211e2b353b46636944bbad9badd687a524350de1f7`.
