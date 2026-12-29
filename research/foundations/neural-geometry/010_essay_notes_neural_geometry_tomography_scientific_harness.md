# Essay Notes: Neural Geometry, Neural Tomography, and the Scientific Harness

Review date: 2026-07-08

Repo state reviewed: `main` at `4f0022f` (`Update OSTER plan status`), clean against `origin/main` before this notes file was added.

## Goal

Prepare repo-grounded notes for an essay on neural geometry and neural tomography, with specific attention to the software, tooling, and scientific harness built around these methodologies.

The essay should not argue that the repo has proven the scientific thesis. It should argue something stronger and narrower: this repo has turned neural geometry from a compelling visual/metaphorical research direction into a controlled measurement and reconstruction discipline with explicit observer frames, executable validators, negative controls, claim gates, raw-payload boundaries, and local-first reproducibility.

## Boundary

In scope:

- Neural Geometry as the broader field: latent structure in learned representation, behavior, trace, and operational state spaces.
- Neural Tomography as the reconstruction discipline over partial, uncertain, provenance-rich observations.
- Structural Neural Observability (SNO) as the measurement program for observer-frame fidelity.
- Structural Abstraction Tomography / tomology as the implemented diagnostic chain around cyclic concept families.
- OSTR and OSTER as the open-set registry and future signal/object model for tomography.
- The repo's Python package, `ng-*` command surface, protocols, tests, validators, report packages, local lab runbooks, and product architecture.

Out of scope:

- Claiming model-level SNO validity.
- Claiming topology recovery on activations.
- Claiming behavior alignment, H1/H2 validation, arithmetic mechanisms, steering safety, production readiness, clinical/biological validity, or quantum advantage.
- Treating dashboards, visualizations, or metadata reports as proof of latent geometry.

## Non-goals

- Do not write a publication-ready essay in this file.
- Do not collapse SNO into Goodfire replication.
- Do not describe MFKAN, OSTER, SAT, OSTR, or active tomography as validated science beyond the repo's evidence classes.
- Do not expose private Horizon/DKM implementation details or raw payload paths beyond the documented local-lab boundary.

## Assumptions

- The canonical source for supported code and claim boundaries is `README.md`, `docs/`, `pyproject.toml`, `protocols/`, `src/neural_geometry/`, and `tests/`.
- The writing workspace can use a more narrative voice, but it must defer to `docs/validation.md`, `docs/evidence-map.md`, and `docs/research-charter.md` when there is tension.
- The most useful essay is not a generic introduction to neural geometry. It is a systems essay about building a scientific instrument around a young methodology.

## Evidence Class

These notes are an internal essay-preparation artifact. They summarize implemented repo facts, documentation claims, current plans, and writing strategy. They are not benchmark evidence, manuscript evidence, or a citation audit.

## Validation Path

Before promoting these notes into a third draft:

1. Re-read `README.md`, `docs/research-charter.md`, `docs/formal-framework.md`, `docs/research-overview-map.md`, `docs/evidence-map.md`, `docs/validation.md`, and `docs/plans/neural-geometry-tomology-research-arc.md`.
2. Search the resulting essay for unsafe upgrades: `prove`, `validated steering`, `certify`, `production`, `clinical`, `biomarker`, `quantum advantage`, `ground truth latent geometry`.
3. Keep claims about Goodfire, Wurgaft et al., and Feucht et al. attributed and evidence-classed.
4. Run docs hygiene before treating the draft as repo-ready:

```sh
uv run python scripts/validate_stage.py docs
```

## Risks and Rollback

Main risk: the essay may make the harness sound like scientific proof rather than proof that the scientific workflow is becoming falsifiable.

Rollback: delete this notes file or replace it with a stricter source-map packet. No code or docs depend on it.

## Core Essay Thesis

The important work here is not "we found shapes in activations." The important work is building the machinery that decides when a shape is a measurement, when it is an observer-frame artifact, when it is only a diagnostic row, and when it deserves stronger scientific attention.

Neural geometry provides the object of interest. Neural tomography provides the reconstruction problem. SNO provides the measurement discipline. The repo provides the harness that keeps all three from becoming visual storytelling.

Possible thesis sentence:

> Neural geometry becomes scientifically useful only when it is paired with tomography and a software harness that can declare the observer frame, preserve provenance, reject raw-payload leakage, run positive and destructive controls, package failures, and block claim upgrades until the evidence class changes.

## Naming Hierarchy

Use this hierarchy consistently:

| Name | Role in the essay | Current repo status |
| --- | --- | --- |
| Neural Geometry | The broader empirical field: learned systems can organize concepts, behavior, and computation in latent geometric structures. | External field and motivation, not the repo's whole identity. |
| Neural Tomography | Reconstruction discipline: infer candidate geometry from partial activation, behavior, trace, projection, and observer slices. | Program arc plus early synthetic/metadata tooling. |
| Structural Neural Observability (SNO) | Measurement program: test whether an observer frame preserves metric, topology, density, neighborhoods, behavior correspondence, and navigable paths. | Repo research spine with formal metrics and validation surfaces. |
| Structural Abstraction Tomography / tomology | Implemented cyclic diagnostic chain: decomposition, atlas, layer profile, pattern catalog, transition matrix, OSTR. | Metadata-only diagnostic infrastructure, not benchmark proof. |
| OSTR | Open-Set Tomology Registry for residuals, ambiguity, compatibility, novelty candidates. | Implemented diagnostic registry layer. |
| OSTER | Future/general signal object model: observations, partial geographies, candidate geometries, reconstructions, quantum jobs. | Contract plus synthetic partial-geography, reconstruction ladder, and active tomography benchmark. |
| Horizon Geometry Lab / Neural Atlas | Product architecture consuming validated frame-indexed structural summaries. | Product plan and architecture, not a production surface. |

## Repo Facts Worth Using

These numbers are useful to make the essay concrete:

- 84 tracked Python modules under `src/neural_geometry/`.
- 195 declared `ng-*` command entry points in `pyproject.toml`.
- 84 tracked pytest files under `tests/`.
- 56 tracked JSON protocol files under `protocols/`.
- 31 tracked Markdown docs under `docs/`.
- Current recent commits are OSTER-heavy: active tomography benchmark, OSTER synthetic reconstruction ladder, OSTER plan/status docs, and dual-Mac local-lab tooling.

Use those counts as evidence that the repo has become a real scientific harness, not just an essay repository.

## Source Map

Use these as primary repo anchors:

- `README.md`: top-level thesis, evidence boundary, reading order, executable surfaces, local artifact policy.
- `docs/research-charter.md`: SNO thesis, Goodfire differentiation, research questions, claim discipline.
- `docs/formal-framework.md`: observer frame, Projection Shadow Error, Structural Observability, LGD, LGDisc, navigation-before-intervention.
- `docs/research-overview-map.md`: research stack, implemented evidence ladder, track map, current executable OSTER wedge.
- `docs/evidence-map.md`: external anchors, safe claims, unsafe overclaims, Goodfire-specific citation posture.
- `docs/experiment-plan.md`: validation trajectory map and benchmark ladder.
- `docs/product-architecture.md`: Horizon Geometry Lab, Neural Atlas, Frame Explorer, Geometry Engine, Shadow Engine, Decision Path Simulator.
- `docs/validation.md`: executable command ledger and supported evidence boundaries.
- `docs/plans/neural-geometry-tomology-research-arc.md`: best current framing of Neural Geometry versus Neural Tomography versus SNO.
- `docs/plans/horizon-neural-tomography-quantum-geometry-program.md`: OSTER object model, reconstruction ladder, active tomography, quantum branch controls.
- `docs/plans/activation-backed-observer-engineering-plan.md`: activation-backed observer gates, baseline-first discipline, package validators.
- `docs/runbooks/local-lab-environment.md`: outside-Git lab root, cache policy, W&B offline mode, local model registry, local-first validation.
- `docs/reviews/current-state-confidence-map.md`: strongest internal confidence/weakness summary.
- `writing/neural_geometry_second_drafts/00_third_draft_sno_sat_alignment.md`: editorial naming and SAT/OSTR boundary.

Core code surfaces:

- `src/neural_geometry/sno_metrics.py`: canonical SNO metric namespace and validation.
- `src/neural_geometry/synthetic_fixtures.py`, `metric_reports.py`, `topology_reports.py`: known-geometry positive and destructive controls.
- `src/neural_geometry/prompt_sets.py`, `smoke_gpt2.py`, `smoke_suite.py`: prompt fixtures, local model smokes, suite summaries, report packages.
- `src/neural_geometry/benchmark_contracts.py`, `cyclic_benchmark.py`, `cyclic_benchmark_runner.py`, `cyclic_benchmark_gates.py`: cyclic benchmark contracts, plans, payload helpers, G1-G7 gates.
- `src/neural_geometry/cyclic_tomography_atlas.py`, `cyclic_tomology_layer_profile.py`, `cyclic_tomology_pattern_catalog.py`, `cyclic_tomology_transition_matrix.py`, `cyclic_tomology_open_registry.py`: SAT/tomology chain.
- `src/neural_geometry/signature_fidelity_*`: OSTR-derived metadata, baseline, MFKAN-style, activation-backed, activation-aligned, and gate surfaces.
- `src/neural_geometry/tomographic_*`: tomographic scan/readout, surrogate datasets, baseline observers, MFKAN-style diagnostic runners, feature surfaces.
- `src/neural_geometry/oster_*`: OSTER object-model contract, synthetic partial-geography benchmark, reconstruction ladder, active tomography benchmark.
- `src/neural_geometry/lab_index.py`, `model_ladder.py`, `llama_tomographic_ladder.py`: metadata-only local-lab dashboarding and scale-up readiness.

## Software Harness Pattern

The essay should explain the harness as a set of scientific constraints encoded in software:

1. Contract before result.
   - Prompt sets, smoke suites, benchmark manifests, split manifests, gate reports, activation manifests, behavior manifests, metric-bundle manifests, OSTER records.
   - This prevents "we saw something interesting" from becoming the first artifact.

2. Observer frame before geometry.
   - Every artifact must name model/system, layer/state, token/time, prompt distribution, projection, metric, density/sampling, and intervention family where relevant.
   - Core invariant: no geometry is valid without its observer frame.

3. Known-geometry controls before open-ended claims.
   - Circle, line, tree, destructive projection.
   - Weekdays/months/letters and shuffled-label controls.
   - Synthetic partial-geography fixtures before model-facing OSTER ingestion.

4. Negative controls are normal, not optional.
   - Shuffled labels, randomized features, destructive projections, split-role rejection, feature-family ablations, random-action active tomography baseline.

5. Metadata-only by default.
   - Reports package summaries, hashes, IDs, gates, and limitations.
   - Raw prompts, activations, logits, hidden states, tensors, metric arrays, model outputs, W&B payloads, and weights stay outside Git.

6. Validators block claim drift.
   - Validators reject raw payload markers, unsafe claim classes, missing observer frames, missing uncertainty, missing provenance, missing limitations, bad controls, and manifest hash drift.

7. Failure preservation is part of the science.
   - OSTR residuals, failed gates, ambiguous reconstructions, destructive-control ambiguity, and active-tomography pre-query ambiguity are not swept away.

8. Local-first execution is an epistemic strategy.
   - MacBook/dual-Mac lab, small model registry, local caches, W&B offline, `$NG_LAB_ROOT/` outside Git.
   - The point is not "small models are enough." The point is that measurement tools should be falsified cheaply before scale makes error expensive.

9. Product surfaces are downstream of claim boundaries.
   - Horizon Geometry Lab and Neural Atlas consume frame-indexed structural summaries.
   - The Decision Path Simulator remains simulation-only until separate safety gates exist.

## Scientific Harness Layers

### Layer 1: Formal Frame

The formal framework turns geometry into a declared relation:

```text
F = (ell, tau, D, pi, d, mu, I)
M^{(F)}_{ell,C}
```

This matters because two observers can see different structures in the same model. The essay should make this vivid: a probe, a sparse dictionary, a UMAP plot, a dashboard metric, and a steering vector are all measurement devices. The question is not whether they show structure. The question is what they preserve and what they distort.

### Layer 2: Synthetic Ground Truth

Synthetic fixtures are the ice bath and boiling water for the instrument:

- If a metric cannot preserve a known circle, line, or tree, it should not be trusted on unknown model geometry.
- If a destructive projection does not fail, the gate is not meaningful.
- The point is calibration, not pretending toy data is model data.

### Layer 3: Prompt and Smoke Protocols

Prompt sets and smoke suites define controlled observer frames over small models:

- cyclic concepts: weekdays, months, clock hours, chromatic notes, compass octants, mod residues;
- sequential concepts: letters;
- operation-like fixtures: mod10 addition and month-offset addition;
- controls: shuffled labels, identity controls, line-order controls, multi-template variants.

These are not mechanism claims. They are fixture contracts and model-plumbing tests.

### Layer 4: Benchmark Contracts

The cyclic benchmark layer is important because it separates:

- split/gate/run/report contract readiness;
- payload writing outside Git;
- metadata-only artifact manifests;
- G1-G7 gate evaluation;
- failure taxonomy and claim-blocking behavior.

This is the transition from "smoke runs happened" to "benchmark evidence could eventually be produced without confusing payloads, summaries, and claims."

### Layer 5: SAT / Tomology

Structural Abstraction Tomography is the current diagnostic chain:

```text
abstraction decomposition
  -> tomography atlas
  -> layer profile
  -> pattern catalog
  -> transition matrix
  -> open-set tomology registry
```

Essay framing:

SAT is not proof of latent geometry. It is a diagnostic map of what the declared observer frames made visible, where compatibility or ambiguity appears, and which residuals should remain open rather than forced into a closed taxonomy.

### Layer 6: Signature/Fidelity Observers

The signature/fidelity and activation-backed observer surfaces ask a narrower question:

Can repository-defined diagnostic labels be predicted from metadata-only or activation-aligned aggregate features under grouped split and control discipline?

That is useful because it tests whether the harness has signal. It is not evidence that a learned observer discovered true latent geometry.

The baseline-first sequence matters:

```text
metadata rows
  -> grouped splits
  -> majority/scalar/ridge/centroid baselines
  -> negative controls
  -> MFKAN-style diagnostic observer
  -> comparison package
  -> sensitivity package
  -> claim-blocking gate
```

### Layer 7: OSTER and Active Tomography

The most current repo direction is OSTER:

- `ModelSpec`
- `PromptSpec`
- `TomographyObservation`
- `PartialGeography`
- `CandidateGeometry`
- `ReconstructionAttempt`
- `QuantumJobRecord`

The key idea: the scientific object is not an activation dump. It is a typed observation with measurement operator, uncertainty, provenance, raw-payload boundary, and claim classification.

The synthetic OSTER ladder now does three things:

1. Build an object-model contract that requires observer frame, uncertainty, provenance, raw-payload exclusion, failed reconstruction preservation, and classical baselines for quantum jobs.
2. Build synthetic partial geographies and candidate reconstruction attempts over known hidden graph structures.
3. Run a one-step active tomography benchmark where an entropy-reduction policy selects an additional synthetic observation and must beat a random-action control.

Essay significance:

This is the shift from passive observation to experiment planning. Horizon becomes not just a dashboard, but a control plane for deciding which observation would reduce structural uncertainty.

## Current Strongest Claims

Safe claims:

- The repo now contains a broad executable validation harness for SNO and neural tomography research.
- The harness is contract-first, validator-backed, metadata-safe, and claim-disciplined.
- Synthetic positive/destructive controls exist for metric and topology sanity checks.
- Prompt-set and smoke-suite validators reduce fixture drift and payload leakage.
- Cyclic tomology artifacts preserve diagnostic structure, ambiguity, transitions, and open-set residuals.
- Signature/fidelity and activation-backed observer layers are diagnostic prediction surfaces over repository-defined labels.
- OSTER synthetic partial-geography, reconstruction ladder, and active tomography benchmarks are implemented synthetic diagnostic infrastructure.
- Horizon Geometry Lab / Neural Atlas has a product architecture that can consume validated structural summaries without turning them into production steering claims.

Unsafe claims:

- The repo proves neural networks have recoverable manifolds.
- The repo validates topology recovery on model activations.
- SAT proves cyclic concept geometry in open models.
- OSTR entries are labels of true latent geometry.
- MFKAN observers discover latent state.
- Activation-backed aggregates establish SNO validity.
- Active tomography is ready for model-facing production use.
- The quantum branch has demonstrated advantage.
- Steering or control is safe.

## Essay Outline Option

Working title:

> From Neural Geometry to Neural Tomography: Building the Scientific Harness for Observer-Frame AI

### 1. Opening: The Problem With Pretty Geometry

Start with the temptation: embeddings, UMAP plots, sparse features, and steering vectors make high-dimensional models feel visually intelligible. But a visible structure is not yet a measurement. A map can be useful and misleading at the same time.

Core line:

> The first question is not "what shape did we see?" It is "what observer produced that shape, and what did it destroy?"

### 2. Neural Geometry Names the Object

Define neural geometry as latent structure in representation and behavior spaces. Bring in Goodfire and related work carefully as external anchors. Keep language attributed.

Contrast local linear approximations with global structure:

- concept vectors as tangent directions, chords, secants, or probe artifacts;
- sparse features as local patches;
- projections as observer frames.

### 3. Neural Tomography Names the Scientific Problem

Explain that we rarely see the whole object:

- activations are slices;
- output distributions are behavior projections;
- probes and SAEs are measurement operators;
- layers and token positions are partial views;
- dashboards are summaries of summaries.

Tomography asks how partial views compose into a candidate atlas with uncertainty, seams, folds, residuals, and failed reconstructions.

### 4. SNO Names the Measurement Discipline

Introduce observer frames and metrics:

- `PSE`, `PS`, `SO`, `LGD`, `LGDisc`;
- topology preservation;
- behavior-geodesic correspondence;
- coverage and stability;
- navigation-before-intervention.

Key point:

SNO does not replace mechanistic interpretability. It decides whether the frame used by an interpretability method is faithful enough to trust.

### 5. The Repo as Scientific Instrument

This is the central section. Describe the software stack as an epistemic control system:

- `pyproject.toml` with 195 `ng-*` commands;
- `protocols/` for prompt sets, smoke suites, models, and benchmark contracts;
- `src/neural_geometry/` as command implementation;
- `tests/` as claim-boundary enforcement;
- `docs/validation.md` as command ledger;
- local lab runbooks as operational boundary.

Make the argument that good scientific software is not just code that computes. It is code that prevents premature interpretation.

### 6. Controls, Gates, and Report Packages

Use concrete examples:

- destructive projection must fail;
- shuffled labels must fail;
- random-action active tomography is the baseline;
- validators reject raw tensors and upgraded claim classes;
- report packages carry limitations alongside JSON.

Line to use:

> The harness treats failed controls as first-class artifacts, because unexplained success is less informative than a failure that survives inspection.

### 7. SAT, OSTR, and OSTER

Explain the evolution:

- SAT/tomology organizes cyclic diagnostic outputs into atlas/profile/catalog/transition/registry artifacts.
- OSTR keeps the registry open for ambiguity and novelty.
- OSTER generalizes toward typed observations, partial geographies, candidate geometries, reconstruction attempts, and quantum job records.

Do not overclaim. Emphasize that this is the bridge from diagnostic observer metadata to reconstruction-grade science.

### 8. Horizon and Neural Atlas

Translate to product architecture:

- Frame Explorer;
- Manifold Atlas;
- Shadow Map;
- Tomology Registry;
- Structural SLO Console;
- Decision Path Simulator.

The product story is not "interpretability dashboard." It is geometry-aware observability for AI, agents, and complex operational systems. Product claims stay downstream of validation.

### 9. The Current Evidence Boundary

State plainly:

The repo has high confidence in its harness and low confidence, by design, in the strongest scientific claims. That is the correct state. The system is being built to prevent itself from sounding more certain than it is.

### 10. Close: A New Kind of AI Instrumentation

Close on the methodological claim:

Neural geometry becomes serious when it stops being a picture and becomes an instrument. Neural tomography becomes serious when every partial view carries its frame, uncertainty, provenance, controls, and failure modes. This repo is the beginning of that instrument.

## Possible Titles

- From Neural Geometry to Neural Tomography
- Neural Geometry Needs a Scientific Harness
- The Shape Is Not the Measurement
- Observer Frames, Projection Shadows, and the Geometry of Learned Systems
- Building an Instrument for Neural Geometry
- Neural Tomography: From Pretty Maps to Falsifiable Structure
- No Geometry Without an Observer Frame

## Language Bank

Strong phrases:

- "observer-frame discipline"
- "geometry-aware observability"
- "partial geographies, not raw dumps"
- "metadata-only by default"
- "claim-blocking gates"
- "navigation before intervention"
- "failed controls as first-class artifacts"
- "local explanations can be globally misleading"
- "the map is an instrument, not the terrain"
- "a shape is not evidence until the observing frame is declared"
- "software as epistemic boundary"
- "contracts before claims"
- "tomography turns slices into uncertain candidate atlases"

Avoid or heavily qualify:

- "proves"
- "discovers true latent geometry"
- "validated steering"
- "safe control"
- "production-ready"
- "biomarkers"
- "quantum advantage"
- "certifies"
- "ground truth model manifold"

## Specific Examples to Use

### Destructive Projection

Use the destructive-projection fixture as the simplest example of scientific humility. The harness must not only recognize a circle when preserved; it must reject a projection that destroys the structure.

### Shuffled Labels

Use shuffled-label prompt sets to explain why model smoke runs are not enough. A positive run means little unless the paired control fails in the expected way.

### OSTER Active Tomography

Use active tomography as the most current and interesting example:

The system starts with an intentionally ambiguous partial graph. It chooses a next observation by expected entropy reduction. It compares against a random-action control. It preserves the pre-active ambiguity record. This is the beginning of Horizon as an experiment planner rather than a passive viewer.

### Raw Payload Boundary

Use the local lab policy to show operational maturity:

The repo can be public/portable because raw prompts, activations, logits, tensors, metric arrays, model outputs, W&B payloads, and weights stay outside Git. The committed artifacts are contracts, manifests, validators, summaries, hashes, and limitations.

## Essay Claim Ladder

Use this ladder to keep the essay honest:

1. Implemented fact: the repo has contracts, commands, tests, validators, protocols, and docs.
2. Implemented diagnostic: synthetic controls, smoke packages, tomology artifacts, OSTER synthetic benchmarks.
3. Research hypothesis: SNO metrics will predict observer-frame fidelity and later intervention risk.
4. Product plan: Horizon/Neural Atlas can expose frame-indexed geometry, shadow maps, and simulation-only navigation.
5. Unsupported claim: validated model-level topology recovery, behavior alignment, steering safety, quantum utility.

## Suggested Opening Draft

High-dimensional AI systems now generate beautiful maps. We can project activations, label sparse features, draw concept directions, cluster behaviors, and watch agent traces move through dashboards. The problem is that a beautiful map is not yet a measurement.

Every map has an observer. A probe observes through a classifier. A sparse dictionary observes through a decomposition. A UMAP plot observes through a projection. A steering vector observes through a path it assumes is admissible. Each can preserve something real and destroy something essential.

Neural geometry asks what structure learned systems may contain. Neural tomography asks what can be reconstructed from partial views. Structural Neural Observability asks whether the frame we used to see the structure preserved enough of the metric, topology, density, neighborhoods, and navigable paths to trust the result.

The work in this repo is the harness around that question.

## Open Questions Before Drafting

- Should the essay be public-facing, investor/partner-facing, or technical-lab-facing?
- Should it introduce "Structural Abstraction Tomography" by name, or keep SAT as an internal term and foreground "neural tomography"?
- Should OSTER be described as an internal object model, or should the essay keep it abstract as "a typed signal registry"?
- Should the product section name Horizon Geometry Lab / Neural Atlas directly, or close with product implications without branding?
- Should the opening cite Goodfire explicitly, or start from general interpretability/projection failure and bring Goodfire in section 2?

## Recommended Drafting Direction

For a public essay, lead with "No geometry without an observer frame." Use SNO as the core program name, Neural Tomography as the methodological expansion, and Horizon/Neural Atlas only near the end as the product translation.

For an investor/partner memo, lead with "geometry-aware observability for AI systems" and make the repo harness the moat: 195 commands, protocols, validators, claim gates, local-lab discipline, and product architecture that can consume validated artifacts.

For a technical lab note, lead with the OSTER transition: typed observations, partial geographies, candidate geometries, reconstruction attempts, entropy-driven acquisition, and synthetic controls before model-facing ingestion.
