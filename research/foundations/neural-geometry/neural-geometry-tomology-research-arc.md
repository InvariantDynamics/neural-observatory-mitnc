# Neural Geometry and Tomology Research Arc

## Goal

Tie the Neural Geometry and Neural Tomography schematics into the existing Structural Neural Observability metric stack, validation trajectory, and product/research scope.

The research arc is not to replicate any single external paper or recover one privileged mechanism. The mission is to build a disciplined science and tooling stack for observing, reconstructing, comparing, and navigating the native geometries constructed by neural systems from partial observations.

## Boundary

In scope:

- activation, behavior, trace, and operational geometries under declared observer frames;
- partial observation and reconstruction of latent representational geometry;
- global-local intelligibility, atlas construction, tomology patterns, and open structural registries;
- existing SNO metrics: `PSE`, `PS`, `SO`, `LGD`, `LGDisc`, topology preservation, activation-behavior geodesic correlation, and later off-manifold/navigation metrics;
- metadata-only diagnostic artifacts already implemented in the cyclic tomology chain.

Out of scope for this arc unless later gated:

- claims of full model understanding;
- causal mechanism proof from geometry alone;
- production steering or safety certification;
- biological, medical, regulatory, or operational deployment claims;
- treating a visualization as latent ground truth.

## Non-goals

- Do not collapse Neural Geometry into mechanistic interpretability.
- Do not treat sparse features, probes, steering vectors, or low-dimensional maps as globally faithful by default.
- Do not require Goodfire-style paper replication as the research objective.
- Do not require smooth manifolds where the better object is graph-like, stratified, singular, branched, fibered, or only locally manifold-like.

## Assumptions

- Neural systems construct internal representational structure that can be partially observed through activations, outputs, traces, probes, projections, and behavior distributions.
- Every observer frame is lossy. The scientific question is not whether a frame sees structure, but whether it preserves the relevant metric, topology, density, neighborhoods, transitions, and navigable paths.
- Local explanations can be locally correct and globally misleading. A local tangent patch, sparse feature, or steering vector can be true in one region while failing as a map of the surrounding geometry.
- Tomology is the reconstruction discipline: infer latent geometry from many partial activation/behavior/trace slices plus model dynamics and declared priors.

## Evidence class

This document is a **research and engineering plan**. It integrates existing implemented diagnostic surfaces with proposed formal scope. It does not upgrade any existing smoke, tomology, surrogate-observer, or dashboard artifact into benchmark evidence, SNO evidence, topology recovery evidence, DSSM truth, behavior-alignment evidence, or steering safety evidence.

## Validation path

- Documentation validation: `uv run python scripts/validate_stage.py docs`.
- For supported code changes, use the exact command set in [`../validation.md`](../validation.md).
- For future tomology extensions, require metadata-only artifact contracts, raw-payload exclusion, positive/control surfaces, and report-package validators before model-level claims.

## Risks and rollback

- **Overclaim risk:** framing can sound like complete interpretability. Mitigation: keep evidence classes and observer-frame boundaries explicit.
- **Visualization risk:** schematics may be mistaken for evidence. Mitigation: define them as conceptual observer frames, not empirical outputs.
- **Metric drift risk:** new language may diverge from implemented metrics. Mitigation: map every concept to existing metric families or mark it as planned.
- **Rollback:** remove this plan and its cross-links; no executable artifacts depend on it.

## Schematic interpretation

The two schematics define complementary layers of the program.

### Neural Geometry

Neural Geometry studies the organization of representations in activation, behavior, trace, or operational state space:

- inputs map into latent coordinates;
- local neighborhoods, clusters, geodesics, anisotropy, curvature, density, and boundaries shape what the system can separate, generalize, reason over, and fail on;
- invariants and symmetries describe transformations that preserve task-relevant identity or behavior;
- functional consequences appear as separability, reasoning trajectories, compression, brittleness, out-of-distribution behavior, robustness, and adaptation.

This corresponds to the existing frame-indexed representation manifold in [`../formal-framework.md`](../formal-framework.md):

```text
h_ell(x) in R^{d_ell}
M^{(F)}_{ell,C}
F = (ell, tau, D, pi, d, mu, I)
```

### Neural Tomography

Neural Tomography is the reconstruction discipline over partial observations:

- activation slices across layers, token positions, prompts, behavior states, projections, probes, or traces are partial views;
- model dynamics provide an inductive prior over how internal states evolve;
- reconstruction produces a candidate latent geometry with explicit uncertainty and observer-frame distortion;
- multiple slices are combined into an atlas, not a single privileged map.

Tomology is the metadata and diagnostic layer that organizes these reconstructions into patterns, transitions, residuals, novelty candidates, and open-set registry entries. The implemented cyclic tomology chain is an early metadata-only slice of this larger reconstruction program.

## Metric mapping

| Schematic object | Existing or planned SNO observable | Role |
| --- | --- | --- |
| Representational manifold | `M^{(F)}_{ell,C}`, kNN graph, graph geodesics, diffusion distances | Candidate latent geometry under frame `F`. |
| Partial views / activation slices | observer frame `F`, coverage, layer/token/prompt slices | Declares what is observed and what is missing. |
| Projection or probe | `pi`, projection family, sparse dictionary, dashboard/readout frame | Measurement operator that may preserve or distort structure. |
| Reconstruction quality | `PSE_F`, `PS_F`, `SO_F` | Measures metric preservation and composite structural observability. |
| Local tangent patch | local neighborhood graph, tangent estimate, anisotropy spectrum | Local chart; useful but not globally sufficient. |
| Local geometry failure | `LGD_F(x; r)`, `LGDisc(x)` | Flags local distortion or guidance disagreement. |
| Topology / holes / branches / closures | topology preservation, threshold signatures, future TDA/persistent homology | Captures structure not reducible to local distance. |
| Reasoning trajectory | layer/token trajectory, behavior path, geodesic path | Observed path across representation or behavior geometry. |
| Compression and brittleness | density, margin, neighborhood collapse, high `LGD` / high `LGDisc` | Candidate fragile or poorly resolved region. |
| OOD / anomaly | density support, open-set tomology residual, OSTR novelty candidate | Region outside known atlas support. |
| Functional consequence | activation-behavior geodesic correlation, behavior gates, calibration | Tests whether geometry aligns with behavior without proving causality. |
| Navigation safety | off-manifold energy, path naturalness, intervention degradation | Downstream simulation-only control surface, not current steering evidence. |

## Global locality

Global locality is the central tomological problem.

A local observer frame is useful when it explains a neighborhood. It becomes globally navigable only when overlapping local charts compose without accumulating unacceptable distortion, contradiction, or off-manifold drift.

Operationally, a geometry has strong global locality when:

1. local neighborhoods preserve intrinsic distances under frame `F`;
2. adjacent charts agree on overlap regions;
3. paths across multiple charts remain behaviorally and geometrically coherent;
4. closed loops do not accumulate large unexplained residuals;
5. local explanations remain stable under admissible frame perturbations;
6. transition seams, singularities, folds, and compressed regions are explicitly marked.

Candidate observables:

- local `LGD_F(x; r)` field;
- local `LGDisc(x)` field;
- chart-overlap consistency;
- loop or holonomy residual;
- seam density and transition entropy;
- `SO_F` stability across layers, token positions, prompts, metrics, and model families;
- OSTR residual/novelty rate;
- behavior-geodesic mismatch along paths.

This is why local mechanistic methods remain incomplete when used alone. A sparse feature, linear probe, local tangent, or steering vector may be intelligible within one chart but still fail global navigability if it crosses an unmarked seam, fold, compressed region, or observer shadow.

## Tomology object model

Tomology should treat the following as first-class diagnostic objects:

| Object | Definition | Metric connection |
| --- | --- | --- |
| Patch | Locally coherent region under an observer frame. | low local `LGD`, low `LGDisc`, stable neighborhoods. |
| Seam | Boundary where structural regime changes. | rising `LGDisc`, transition-matrix edge, low overlap consistency. |
| Fold | Many-to-one compression of distinct states. | margin collapse, high local density distortion, topology loss. |
| Corridor | Traversable path preserving semantic/behavioral continuity. | low path energy, stable behavior-geodesic agreement. |
| Singularity | Region where chart quality collapses. | high `PSE`, high `LGD`, low `SO`, unstable topology. |
| Attractor basin | Region where trajectories converge to similar behavior or state. | path convergence, density concentration, behavior compression. |
| Observer shadow | Distortion introduced by measurement/projection. | high `PSE`, low `PS`, failed controls. |
| Residual | Structure not explained by current registry. | OSTR novelty candidate, open-set signature. |

## Relation to current implementation

Current implemented surfaces already provide pieces of this arc:

- synthetic metric/topology controls validate toy preservation and destructive-projection failure behavior;
- prompt-set fixtures and smoke-suite specs define controlled observer frames;
- GPT-2/Pythia smoke runs produce hidden-state summaries, distance summaries, and structure-recovery reports;
- cyclic family and behavior diagnostics separate structural recovery from surface behavior;
- abstraction decomposition, tomography atlas, layer profile, pattern catalog, transition matrix, and OSTR provide a metadata-only tomology chain;
- signature/fidelity baseline and neural surrogate observers test whether repository-defined observer labels can be predicted under controls;
- activation observer gates and family-readiness packages keep missing/failed gates visible before scale-up.

These are infrastructure and diagnostic evidence. The next phase is to make the atlas-building loop more general, not to overfit to cyclic prompt tasks.

## Next executable slice

The next implementation should build an atlas-level report over existing metadata-only outputs that explicitly separates:

1. observed structure;
2. observer frame;
3. reconstruction confidence;
4. local/global distortion markers;
5. controls and failed controls;
6. OSTR residuals and novelty candidates;
7. claim boundary.

Minimal command target:

```text
ng-tomology-atlas-readout \
  --atlas <tomography_atlas.json> \
  --layer-profile <tomology_layer_profile.json> \
  --pattern-catalog <tomology_pattern_catalog.json> \
  --transition-matrix <tomology_transition_matrix.json> \
  --open-registry <open_tomology_registry.json> \
  --output /tmp/ng-tomology-atlas-readout/readout.json
```

The report should remain metadata-only. It should not render raw prompts, logits, activations, tensors, metric arrays, top-token rows, W&B internals, or model weights. It should not upgrade any artifact into benchmark evidence.

## Product/tooling implication

The product surface is not a “feature viewer.” It is mission control for neural geometry:

- Frame Explorer: what observer frame is active?
- Manifold Atlas: what patches and regions are visible?
- Shadow Map: where does the observer frame distort?
- Tomology Registry: what patterns, seams, residuals, and novelty candidates exist?
- Structural SLO Console: which maps are reliable enough for monitoring?
- Decision Path Simulator: simulation-only path reasoning after maps are validated.

The governing invariant remains:

> No geometry, chart, score, report, or path is valid unless it names the observer frame that produced it.
