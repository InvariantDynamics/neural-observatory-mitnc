# B0.D1 Public Dataset Source Intake

**Status:** Implemented locally

**Evidence class:** `SOURCE_SNAPSHOT_METADATA_ONLY`

**Payload access authority:** `NONE`

**Analysis authority:** `NONE`

**Scientific claim authority:** `NONE`

**Sequence note:** B0.D1 closes a missing B0 data-governance deliverable. It is
parallel to the synthetic B0.1-B0.9 implementation sequence and does not
replace or authorize the planned all-degradation bundle-matrix conformance
slice.

## Goal

Freeze the exact public neural-data source candidates already acquired outside
Git into a typed, checksum-bound, fail-closed repository manifest before any
payload is opened or parsed.

## Boundary

The committed contract contains source identifiers, immutable versions,
licenses, access status, subject/session structure, task and modality metadata,
preprocessing state, unresolved channel-roster state, intended research stage,
leakage risks, asset paths, sizes, digests, and split roles.

The contract binds the outside-Git acquisition receipt by SHA-256 through the
`NEURAL_OBSERVATORY_DATA_ROOT` locator. Local binding validation reads only the
sealed acquisition JSON. It does not open, hash, parse, inspect, or stat neural
payload files.

## Non-goals

- No NWB, GDF, ZIP, neural, behavioral, EMG, EEG, EOG, or participant-content
  access.
- No channel or unit roster inference from payloads.
- No preprocessing, feature calculation, observer construction, decoder
  fitting, threshold selection, or split scoring.
- No NLB test, FALCON minival, FALCON held-out calibration, or external
  held-out evaluation access.
- No empirical BCI, biological, medical, clinical, safety, closed-loop,
  mechanistic, or product claim.
- No FALCON H1 DUA acceptance and no mutable FALCON M2 payload acquisition.

## Assumptions

- DANDI published versions and their published SHA-256 digests are the
  authoritative transfer-integrity references for the frozen NWB assets.
- Zenodo record `10694880` and its published MD5 are the authoritative
  transfer-integrity references for the provisional MOABB candidate archive.
- Source metadata is descriptive provenance, not evidence that preprocessing,
  channel identity, task labels, or scientific suitability have been locally
  validated.
- The sealed outside-Git acquisition receipt is immutable for this contract;
  any source update requires a new manifest version and explicit review.

## Dataset and split policy

The manifest contains:

- NLB `MC_Maze` standard, large, medium, and small as B2 primary/scaling
  candidates;
- NLB `Area2_Bump`, `MC_RTT`, and `DMFC_RSG` as separately contracted B2
  replication or transfer candidates;
- published FALCON M1 as a future B3 confirmation candidate;
- Zenodo/MOABB `Kumar2024` as a provisional B5 noninvasive-transfer candidate;
- FALCON M2 and H1 as metadata-only deferred candidates.

All 26 acquired assets remain unconsumed. Training/calibration-labeled files do
not become development-authorized merely because their source names include
those terms. Test, minival, held-out-calibration, and unopened-transfer roles
remain explicitly blocked. Subject/session separation is mandatory for any
future analysis contract.

The human EEG candidate records only aggregate subject/session counts. No
participant identifiers are permitted in Git. Its channel roster remains empty
and unresolved pending a separately authorized human-data management and
payload-inspection plan.

## Input representation and target

- **Input:** committed source and asset metadata plus the sealed acquisition
  receipt JSON.
- **Neural representation:** none.
- **Target or objective:** none.
- **Labels:** none.
- **Decoder outcome:** none.
- **Structural diagnostic:** none.

## Baselines, controls, and leakage checks

No scientific baseline is applicable because no measurement or model runs.
Conformance controls are:

- canonical contract SHA-256 binding;
- closed JSON Schema objects;
- exact dataset, deferred-dataset, asset-count, and byte-count checks;
- unique dataset IDs and dataset/source-path pairs;
- safe relative acquisition paths under `payloads/`;
- digest-algorithm and lowercase-hex validation;
- open CC-BY-4.0 source requirement;
- empty human participant identifier list;
- unresolved channel roster and uninspected preprocessing enforcement;
- false payload-opened and analysis-authorized flags on every asset;
- exact split-role firewall and unconsumed state;
- outside-Git root rejection;
- exact external acquisition receipt digest and inventory equality;
- instrumentation proving local binding reads only the acquisition JSON.

## Interpretation plan

A passing B0.D1 validation means the repository accurately binds a metadata
snapshot of the acquired candidates and refuses authority expansion. It does
not establish that the payloads are scientifically usable, correctly
preprocessed, leakage-free, biologically valid, or suitable for any decoder or
structural-observability claim.

## Risks

- Source filenames may encode split semantics that differ from the future
  Neural Observatory analysis design.
- NLB variants share an animal and task family and therefore are not
  independent replications.
- FALCON calibration and minival surfaces may overlap conceptually or by source
  construction and require explicit duplication checks before use.
- **FALCON M1 subject-count reconciliation (`1` vs `3`):** DANDI `000941`
  (`0.241029.1405`) and the external `acquisition-manifest-v0.1.json` record
  `subject_count: 3` because DANDI encodes each benchmark split
  (`sub-MonkeyL-held-in-calib`, `sub-MonkeyL-held-in-minival`,
  `sub-MonkeyL-held-out-calib`) as a separate DANDI subject namespace. Per
  DANDI `000941` `metadata.json` ("Each dataset split is considered one
  'subject' by the DANDI repository; only data from one monkey is included"),
  all three split namespaces originate from the single macaque `MonkeyL`, so
  `protocols/b0/bci-dataset-manifest-v0.1.json` intentionally records
  `subject_structure.count: 1` (`["MonkeyL"]`) and
  `neural_observatory.datasets.FALCON_M1_SUBJECT_COUNT_RECONCILIATION`
  documents the exact mapping without mutating either frozen manifest.
- The provisional human EEG archive requires participant/session, consent,
  preprocessing, and task-contract review before any content access.
- Channel rosters cannot be validated from registry metadata alone; the
  manifest therefore blocks analysis rather than guessing them.
- The external acquisition receipt establishes source-transfer integrity, not
  long-term storage durability or independent replication.

## Validation path

```shell
python3 scripts/validate_repository.py
NEURAL_OBSERVATORY_DATA_ROOT=/outside/git/public-candidates \
  python3 scripts/validate_repository.py
python3 -m unittest tests.test_bci_dataset_manifest -v
python3 -m unittest discover -s tests -v
```

For the configured local outside-Git snapshot, the focused test also validates
the acquisition-receipt binding while instrumenting file reads to ensure no
payload path is touched.

## Stop condition

Stop when the manifest and schema are closed, every asset is bound to source
path and digest metadata, all split roles remain unconsumed, human identifiers
are absent, the external receipt validates without payload access, mutation
tests fail closed, repository validation passes, and no data analysis or claim
authority is granted.
