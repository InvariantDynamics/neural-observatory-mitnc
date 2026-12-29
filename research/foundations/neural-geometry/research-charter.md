# Structural Neural Observability Research Charter

## Thesis

Modern interpretability methods observe model internals through restricted frames: linear probes, sparse dictionaries, dimensionality reductions, output distributions, dashboards, and intervention paths. These frames can preserve or distort the intrinsic geometry of the learned system.

**Structural Neural Observability (SNO)** quantifies that distortion and uses it to guide safer, more faithful interpretation, monitoring, and control.

The public claim should remain precise:

> Linear probes, sparse features, and low-dimensional projections are observer frames over latent system geometry. Their usefulness depends on whether they preserve the system's intrinsic metric, topology, density, and admissible intervention paths. Structural Neural Observability measures that preservation.

## Field opening

Goodfire's Neural Geometry work frames neural networks as learning curved internal structures that mirror conceptual structure in the world. Their examples include cyclic concepts such as days and months, color-like manifolds, physical dynamics in a mountain-car world model, and reported genomic or biomedical manifolds.

The most important technical opening is causal rather than visual: Goodfire's manifold-steering work reports that interventions following a fitted activation manifold induce more natural behavior trajectories than straight-line steering through ambient activation space on selected benchmark tasks. The associated arXiv paper explicitly reframes steering from “finding the right direction” to “finding the right geometry.”

> Research citation note — Expand this opening with direct citations to Goodfire's “The World Inside Neural Networks,” Wurgaft et al. `arXiv:2605.05115`, and the Goodfire manifold-steering explainer. Preserve “Goodfire reports” / “Wurgaft et al. test” wording and the evidence-map caveat that these sources are a related Goodfire research cluster rather than independent corroboration.

SNO's wedge is different:

> Geometry is not enough. We need observability of geometry under projection.

Goodfire asks whether learned representations contain useful geometry. SNO asks whether the observer frame used to inspect or control that geometry preserves the geometry well enough to trust.

The broader research map is defined in [`research-overview-map.md`](research-overview-map.md). The Neural Geometry and Tomology arc is detailed in [`plans/neural-geometry-tomology-research-arc.md`](plans/neural-geometry-tomology-research-arc.md). That plan treats Neural Geometry as the study of native representational structure and Neural Tomography as the reconstruction discipline over partial activation, behavior, trace, and observer-frame slices. The central problem is **global locality**: local charts, sparse features, probes, tangent directions, or steering vectors can be locally intelligible while remaining globally misleading unless their overlap, seams, folds, residuals, and observer shadows are measured.

## Differentiation from causal-chain interpretability

Goodfire-style mechanistic interpretability and causal abstraction primarily ask:

> Which internal mechanism causes this behavior, and how can it be patched, ablated, or steered?

SNO is not a causal-chain discovery program. It is a structural observability program. Its primary target is **safe navigational awareness** over activation, behavior, and trace geometry:

- what structural patterns are visible under a declared observer frame;
- which invariants persist across prompt surfaces, controls, layers, token positions, checkpoints, or model families;
- where projection, sparse decomposition, distance choice, or token/frame selection distorts the map;
- which regions look off-manifold, unstable, under-sampled, or unsafe to navigate;
- whether a map is faithful enough to support monitoring, guardrails, and later intervention design.

Enhanced steering mechanistics are downstream of this map-building phase. A steering path without validated structural maps, negative controls, frame-fidelity checks, and off-manifold risk estimates is not a safe control surface. SNO therefore treats causal mechanisms and steering methods as later consumers of validated observability artifacts, not as prerequisites for the structural mapping program.

## Relation to existing Structural Observability concepts

> Research citation note — The terms in this table are framework translations from the Structural Observability / Horizon context into Neural Geometry. Until a public theory citation or sibling-repo reference is promoted, treat MOF, Perceptual Shadow, MOFrame, Decision String, LGD, LGDisc, and Structural SLO as framework-defined constructs rather than externally established terminology.

| Structural Observability concept | Neural geometry translation |
| --- | --- |
| Mutual Observability Field (MOF) | latent relational field induced by activations, outputs, prompts, layers, and task constraints |
| Observability manifold | activation / embedding / behavior manifold under a declared frame |
| Perceptual Shadow | distortion induced by projection, sparse decomposition, output-only view, or steering path |
| MOFrame | layer, token position, model family, prompt distribution, projection, metric, and intervention family |
| Decision String | intervention path through activation, behavior, agent-trace, or operational state geometry |
| Local Geodesic Distortion (LGD) | local mismatch between intrinsic neighborhood geodesic distances and observer-frame distances |
| Local Guidance Discordance (LGDisc) | disagreement among local tangent directions, probes, gradients, neighborhoods, or behavior estimators |
| Structural SLO | threshold over geometry metrics: Projection Shadow score, Projection Shadow Error, topology preservation, off-manifold energy, LGD, LGDisc, frame stability |

## Research questions

1. Does Projection Shadow Error predict steering failure, and does the bounded Projection Shadow score anticorrelate with steering failure?
2. Does local curvature predict behavioral instability?
3. Does Local Guidance Discordance (`LGDisc`) identify regime boundaries or failure surfaces?
4. Does behavior geometry pull back into activation geometry in a way that improves intervention paths?
5. Do sparse feature decompositions fragment global manifolds into local chart fragments?
6. Does structural observability vary systematically by layer, token position, prompt distribution, and metric?
7. Can operational telemetry and agent traces be analyzed with the same observer-frame geometry used for model internals?
8. Which local explanations remain globally navigable across chart overlaps, layers, prompt distributions, behavior surfaces, and model families?

## Research tracks

> SME update note — Track 1 now has an implemented cyclic tomology diagnostic path: abstraction decomposition, tomography atlas, layer profile, pattern catalog, transition matrix, and OSTR. This path annotates observer-frame compatibility, layer transitions, ambiguity, and novelty candidates across cyclic prompt families and model scales. It remains diagnostic infrastructure, not benchmark evidence or proof of model-level SNO validity. See [`validation.md`](validation.md) for the supported commands and validators.

> ML/AI SME expansion note — Treat OSTR entries as candidate **surrogate-observer dataset rows**, not labels of true latent geometry. Any future signature/fidelity dataset should declare the target variable, uncertainty source, row provenance, split policy, and negative controls before training. Required first baselines are non-neural: majority/random, scalar-threshold, logistic/linear regression, and tree/gradient-boosting over atlas/profile features. MFKAN or other neural surrogate observers should be considered only after these baselines show calibrated signal under held-out prompt-family, model-family, or time-like splits.

1. **Known-geometry benchmarks** — cyclic, sequential, graph-like, physical-dynamics, and operational toy domains.
2. **Frame fidelity** — compare probes, SAEs, PCA, UMAP, diffusion maps, kNN graph distances, output-probability metrics, and layer-specific frames.
3. **Navigational guardrails before steering** — map reliable regions, distorted frames, off-manifold risks, and admissible movement constraints before comparing intervention paths.
4. **Agent and operations extension** — treat decisions, tool calls, incidents, saturation, and dependency collapse as paths across latent decision geometry.
5. **Scientific discovery** — use embeddings and foundation-model manifolds for hypothesis triage, while preserving strict evidence boundaries.

## Claim discipline

Use these evidence classes:

- **Implemented** — exists in this repo or connected runtime code and has been validated.
- **Planned** — architecturally specified but not implemented.
- **Research hypothesis** — formalized but not yet validated here.
- **External anchor** — supported by cited external literature or lab reports.
- **Speculative** — plausible but not yet grounded enough for product or manuscript claims.

Avoid these overclaims:

- “We can fully understand neural networks.”
- “Manifolds explain every concept.”
- “Geometry-aware steering is always safer.”
- “Sparse autoencoders are wrong.”
- “Goodfire's biomedical results are validated biomarkers.”

Preferred framing:

> SAEs, probes, projections, and steering vectors can be useful local observer frames. SNO measures where they preserve or distort the latent geometry they expose.
