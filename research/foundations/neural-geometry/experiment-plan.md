# Experiment Plan

## Flagship target

**Structural Neural Observability of Cyclic Concepts in Transformer Representations**

Outputs:

- technical memo with explicit evidence classes
- known-geometry benchmark contracts and payload plans
- Horizon visual/demo spec for observer-frame navigation
- Projection Shadow Error / Projection Shadow score / topology / local-order diagnostic metrics
- simulation-only path comparison plan
- research/investor artifact draft with claim boundaries

Current implementation status: the repo now supports synthetic positive/control validation, prompt-set fixture contracts, GPT-2/Pythia smoke execution, smoke-suite summaries/report packages, contract-only Pythia 410M cyclic benchmark planning, local payload-writing helpers, local cyclic payload execution outside Git, G1-G7 gate evaluation, metadata-only emitted manifests, cyclic family diagnostics, and cyclic behavior diagnostics. These surfaces are validation and diagnostic infrastructure, not benchmark evidence by themselves.

> SME update note — The current diagnostic observer layer also includes cyclic abstraction decomposition, tomography atlas, tomology layer profile, pattern catalog, transition matrix, and OSTR. These artifacts organize frame compatibility, layer transitions, low-margin competition, and open-set novelty candidates from existing payload-derived diagnostics. They are not confirmatory benchmark evidence. The next research-engineering dependency is OSTR-derived signature/fidelity rows, then simple baseline surrogate observers before any MFKAN surrogate observer.

> ML/AI SME experiment note — The OSTR-derived dataset should be framed as a small supervised or weakly supervised **observer prediction** experiment: inputs are metadata-only atlas/profile/catalog/matrix features; targets are validator-defined fidelity, ambiguity, residual, or failure-taxonomy labels; outputs are calibrated probabilities plus abstention flags. Minimum decision rule: do not escalate to MFKAN unless a simple baseline beats shuffled-label and randomized-feature controls on held-out families with acceptable calibration error.

## Known-geometry benchmark domains

Use tasks where the conceptual geometry is externally specified.

| Geometry | Domains |
| --- | --- |
| Cyclic | days of week, months, modular arithmetic |
| Sequential | letters, ages, number lines, ordered severities |
| Graph/tree | taxonomy, org charts, service dependencies, phylogenetic toy trees, family relations |
| Physical dynamics | mountain-car-like position/momentum tasks, simple orbital or pendulum states |
| Operational | incident severity, error-budget burn, latency saturation, dependency blast radius, resource contention, queue collapse |

## Data collection

For each concept family, collect activations:

```text
X_{ell,tau} = { h_{ell,tau}(x_i) }_{i=1}^n
```

Record frame metadata for every activation set:

- model and checkpoint
- layer
- token/state index
- prompt/input template
- sampling distribution
- concept label
- behavior target set
- projection method
- metric
- intervention family

## Candidate geometry construction

> Research SME methods-citation note — Before public or manuscript expansion, each estimator below needs a primary-method citation and a stated failure mode. Minimum targets: Isomap for graph-geodesic recovery, diffusion maps for diffusion distances, persistent homology/TDA for Betti-style summaries, UMAP as a visualization/projection method rather than evidence by itself, and information geometry for Hellinger/Fisher behavior metrics. The current repo uses threshold-graph signatures in supported synthetic topology commands; those should not be described as persistent homology.

Use multiple estimators and treat disagreement as signal:

- PCA to intermediate dimension
- kNN graphs and graph geodesics
- Isomap / diffusion distances
- spline fits for known one-dimensional cases
- local tangent-space estimates
- density estimation
- persistent homology for topology
- UMAP only as a visualization layer unless validated by intrinsic-distance preservation

## Behavior manifold

Construct behavior manifolds from output distributions over task-relevant tokens/classes:

```text
p(y | x) in Delta^k
```

Prefer Hellinger or Fisher-style geometry for probability distributions. Avoid treating raw logits as Euclidean ground truth unless justified.

## Core metrics

The Neural Geometry and Tomology research arc in [`plans/neural-geometry-tomology-research-arc.md`](plans/neural-geometry-tomology-research-arc.md) treats these metrics as atlas-building observables rather than standalone proof of a mechanism. The purpose is to estimate where a declared observer frame preserves metric, topology, density, local neighborhoods, behavior correspondence, and navigable paths across partial views.

### Activation-behavior geodesic correlation

```text
rho_geo = corr(d_{M_h}(h_i, h_j), d_{M_y}(y_i, y_j))
```

### Projection Shadow Error and Projection Shadow score

```text
PSE_v1(F) = mean_{S_F}(
  |d_M(h_i,h_j) - alpha_F d_F(pi h_i, pi h_j)|
  / (d_M(h_i,h_j) + epsilon_F)
)
```

`S_F` is preregistered evaluation support. The observer frame declares separate
intrinsic and frame distance metrics/units. `epsilon_F` is the maximum of
`1e-12` times the median positive intrinsic evaluation distance and that
median's ULP. `alpha_F` is either one for matching declared commensurate units
or is locked on named disjoint calibration support, with intrinsic-unit per
frame-unit dimensionality. Evaluation-set scale fitting is forbidden. The
bounded preservation score is:

```text
PS_v1(F) = 1 - clip(PSE_v1(F), 0, 1)
```

These equations now have a deterministic software implementation and reference
fixture. Scientific validity, uncertainty, and claim thresholds remain Stage 2
work; canonical v0 proxy values are not converted into v1 values.

### Topology preservation

Measure persistent topology:

```text
beta_0, beta_1, beta_2, ...
```

Expected examples:

- cyclic concept: persistent `beta_1 = 1`
- tree concept: connected branching without false loops
- ordered sequence: line-like structure without artificial closure

### Intervention naturalness

Compare path-induced behavior to natural behavior trajectories using:

- endpoint accuracy
- path smoothness
- off-concept probability mass
- Hellinger or KL divergence from natural behavior paths
- fluency / degradation where language generation is involved
- off-target behavior
- frame stability across layers and prompt distributions

> Research citation note — Expand Hellinger/Fisher/KL behavior-path metrics with the probability-geometry and information-theory sources listed in `evidence-map.md`, including Hellinger, Bhattacharyya, Amari and Nagaoka, and Kullback and Leibler. These citations justify metric lineage, not behavioral validity of a specific model run.

## Simulation-only navigation comparisons

Intervention comparisons are a downstream research track, not the current evidence boundary. Before any steering claim, the relevant observer frame must declare model/checkpoint, layer, token position, prompt distribution, metric, projection, density support, positive/control surfaces, behavior gate, and off-manifold risk estimate.

Compare at least six intervention families:

1. Linear steering.
2. Local tangent steering.
3. Manifold/geodesic steering.
4. Pullback steering from desired behavior geometry.
5. Density-regularized steering.
6. LGDisc-regularized steering.

Primary hypothesis:

```text
PSE_v1(F) up => off-target steering up
PS_v1(F) down => off-target steering up
```

Secondary hypotheses:

```text
curvature(h) up => output sensitivity up
LGDisc_v1(h) up => transition/failure-boundary proximity up
SO_v1(F) up => intervention naturalness up
```

## Validation Trajectory Map

| Phase | Research deliverable | Product deliverable | Decision criterion |
| --- | --- | --- | --- |
| Contract foundation | SNO charter, formal definitions, prompt-set contracts, split/gate manifests | Frame registry and artifact contract spec | Can every artifact declare its observer frame and claim class? |
| Synthetic controls | Circle/line/tree/destructive-projection fixture gates | Synthetic report packages | Do positive controls pass and destructive controls fail? |
| Smoke and suite layer | GPT-2/Pythia hidden-state smokes and paired suite reports | Smoke report packaging | Can model-facing plumbing run without upgrading claims? |
| Cyclic benchmark payload layer | Pythia 410M execution plan, outside-Git payloads, G1-G7 gate evaluation | Local lab runbook and payload manifest envelopes | Can payloads be generated, checksummed, and gated without raw data in Git? |
| Diagnostic observer layer | Family diagnostics and behavior diagnostics over existing payloads | Report views for failure taxonomy and surface behavior | Can diagnostics explain failures without changing gates? |
| Tomology registry layer | Abstraction decomposition, tomography atlas, layer profile, pattern catalog, transition matrix, and OSTR | Metadata-only observer registry for compatibility, ambiguity, and novelty candidates | Can open-set structural signatures be preserved without closing over unvalidated regimes? |
| Signature/fidelity surrogate-observer layer | Metadata and activation-aligned signature/fidelity rows, baseline observers, MFKAN-style diagnostic observers, comparisons, and sensitivity packages | Metadata-only observer reports for surrogate label prediction | Do simple and neural observers predict repository-defined labels under grouped splits while controls, calibration, abstention, and sensitivity conditions remain visible? |
| Activation-backed gate layer | Conservative structural-observability gate over A1-A8 observer surfaces | Claim-blocking observer-signal gate report/package | Can the surrogate-observer pipeline fail safely before model-family scale-up or any frame-fidelity/product claim is upgraded? |
| Activation observer family-readiness layer | Model-ladder plus per-model activation observer gate readiness report | Metadata-only family scale-up readiness package | Are missing gates, failed gates, runner readiness, and cache gaps visible before cross-model payload execution? |
| OSTER object-model layer | OSTER record contracts for model specs, prompt specs, tomography observations, partial geographies, candidate geometries, reconstruction attempts, and quantum-job records | Schema-level guardrails for future signal registry records | Can observed, derived, inferred, and forecast structures be separated with observer frame, provenance, uncertainty, and raw-payload exclusion? |
| OSTER synthetic reconstruction layer | Synthetic partial-geography fixture, graph-assembly candidate ranking, reconstruction ladder, held-out validation, and failed/ambiguous attempt preservation | Metadata-only reconstruction diagnostic package | Can partial, uncertain synthetic observations constrain known hidden geographies without claim escalation or raw-payload leakage? |
| OSTER active tomography layer | One-step active acquisition over synthetic reconstruction fixtures with expected entropy reduction and random-action controls | Synthetic active tomography diagnostic package | Can the system choose an additional observation that reduces candidate-geometry uncertainty faster than random selection? |
| Multi-step active acquisition layer | Planned richer synthetic hidden geographies, sequential observation policies, destructive controls, and posterior calibration checks | Planned active-tomography workbench | Can active acquisition reduce structural uncertainty across multiple steps and ambiguity regimes before model-facing OSTER ingestion? |
| Frame-fidelity evidence layer | Projection Shadow Error, Projection Shadow score, topology, behavior-gated stability, and negative controls | Neural Atlas / Shadow Map v0 | Do structural signals survive controls, layers, prompt surfaces, and model-family perturbations? |
| Navigation layer | Simulation-only linear/tangent/geodesic/pullback comparisons | Decision Path Simulator v0 | Do validated maps predict where navigation paths become unsafe or off-manifold? |

## Six-month assets

1. Technical manuscript: **Structural Neural Observability: Projection, Manifold Fidelity, and Geodesic Control in Learned Representations**.
2. Benchmark suite with cyclic, sequential, graph-like, and operational toy domains.
3. Horizon Geometry Lab prototype with Frame Explorer, Manifold Atlas, Shadow Map, Structural SLO Console, and simulation-only Decision Path Simulator.
4. Commercial narrative for AI labs, agent developers, and complex operations teams.

Six-month success test:

> Can Horizon demonstrate that its geometry metrics predict when a probe, visualization, dashboard, or steering method will fail?

## Main risks

- **Illusory geometry** — projections invent structure. Mitigation: intrinsic distances, topology tests, held-out validation, and intervention behavior.
- **Smooth-manifold overclaim** — many structures are branched or stratified. Mitigation: use latent geometry as the umbrella.
- **Unvalidated steering** — internal intervention can create liability. Mitigation: analysis-first product posture.
- **Category confusion** — buyers may hear “interpretability” only. Mitigation: lead with geometry-aware observability for AI and operational decision systems.
