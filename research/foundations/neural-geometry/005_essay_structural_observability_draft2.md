# Structural Observability in Neural Networks

*Neural Geometry Notes — Essay 005 | Draft 2*

---

## 2026-05 alignment note

This draft predates the current repo language. The third-draft version should frame Structural Observability as part of **Structural Neural Observability (SNO)** and connect it to **Structural Abstraction Tomography (SAT)**.

SAT is now the implemented diagnostic infrastructure around cyclic abstraction evidence: abstraction decomposition, tomography atlas, layer profile, pattern catalog, transition matrix, and Open-Set Tomology Registry (OSTR). Its current evidence class is diagnostic / metadata-only plumbing. It supports observer-frame comparison, ambiguity detection, residual-structure review, novelty triage, and future dataset design. It does not upgrade the claims in this essay to benchmark evidence, topology-recovery proof, behavior-alignment evidence, arithmetic-mechanism evidence, H1/H2 support, production control, or steering safety.

The body below remains a second draft. Treat the added SAT section as the bridge to the next revision.

---

## 1. The Problem: Seeing Is Not Control

An observation channel can make a concept readable and still fail as an interface for intervention.

That is the difference between seeing and controlling.

A probe may classify a concept. A feature may be human-interpretable. A projection may preserve part of the manifold. None of those facts, by itself, establishes that small movements in the observation space produce precise, local, predictable changes in behavior.

Sarfati et al. make this failure concrete: linearly readable belief-state features can coexist with poor linear control. The feature is visible. The intervention is wrong. Steering along the readable direction pushes the representation off the curved belief manifold and induces coupled shifts the intervention did not intend.

This is a structural problem, not merely an evaluation problem.

Projection Shadow measures whether an observation preserves geometry. Structural Observability asks a stricter question: is the structure recoverable in a way that supports control?

A channel can preserve topology and distances but still have poor control identifiability. Another can support local intervention while collapsing the global topology. A third can preserve the right shape but distort the metric so badly that steering effort is miscalibrated.

Interpretability needs to distinguish these cases.

Structural Observability is the proposed diagnostic.

## 2. The Object: Full Structural Recoverability

Structural Observability evaluates three properties of a concept manifold as seen through an observation channel.

**Topology** is the qualitative shape: connected components, loops, voids, boundaries, branch points. A weekday circle has one component and one loop. A letter interval has one component and no loop. A tree has branch structure. Topology determines which paths are continuous.

**Metric geometry** is the distance structure: which concepts are close, which are far, and how much movement is required to pass between them. Metric geometry determines effort and calibration.

**Controllability** is the local relationship between intervention directions and behavioral effects. A controllable channel lets small, targeted moves in observation space produce small, targeted changes in behavior. An uncontrollable channel produces coupled, ill-conditioned, or non-local effects.

All three are necessary for structural recovery.

Topology without metric gives the right shape but wrong distances.

Metric without topology gives plausible distances on the wrong object.

Topology and metric without controllability give a faithful picture that cannot be used as a reliable control interface.

That is why Structural Observability is not just a richer name for Projection Shadow. It adds the control question.

## 3. The Failure Modes

The decomposition is useful because the failures are different.

**Topology collapse with metric preservation.** A circle can be cut and unfolded into an interval. Local distances may be preserved across most of the structure. Rank-order distance correlations may remain high. But the loop is gone. For weekdays, Monday and Sunday are no longer adjacent. Steering based on this shadow will treat the concept as if it has endpoints.

This is a common risk for low-rank projections and other tools that favor variance over topology. The projection can look orderly while destroying the continuity that matters.

**Correct topology with metric distortion.** A channel can recover the right Betti numbers while warping distances. The concept remains connected. The loop remains a loop. But nearby concepts may appear far apart, and distant concepts may appear close. Steering through this channel becomes miscalibrated: small steps produce large effects in some regions and negligible effects in others.

This risk matters for nonlinear observation maps, including learned encoders whose objectives do not explicitly preserve geodesic structure.

**Geometry without controllability.** A channel can preserve topology and metric geometry while failing as a control interface. The local pullback from observation directions to behavior effects may be low-rank or ill-conditioned. The channel sees the structure but cannot act on it cleanly.

This is the Sarfati-style failure. The feature is readable. The geometry is not enough. Intervention produces coupled shifts or off-manifold movement.

Each failure requires a different remedy. Topology collapse calls for a different observation map. Metric distortion calls for recalibration or a geometry-preserving objective. Control failure calls for a better intervention interface.

A single aggregate proxy cannot tell these apart.

## 4. The Metric

Structural Observability is defined as:

SO = TΩ × MΩ × CΩ

Each component ranges from 0 to 1.

**TΩ: Topology Recoverability.** This measures whether the observed shadow preserves the topological structure of the reference manifold. The protocol computes persistent homology on the latent/reference manifold and on the observed shadow, compares their persistence diagrams, and checks Betti agreement where ground truth is available.

For Tier 1 tasks, validation is direct. Weekdays and months should produce one loop. Letters and ages should not. If a channel hallucinates a loop on letters or collapses the weekday loop, topology recoverability fails.

**MΩ: Metric Recoverability.** This measures whether distances in the observed shadow match distances on the reference manifold. The protocol compares geodesic distance matrices using rank correlation and validates with permutation tests. A high score means the observation preserves relative distances well enough to support geometric reasoning.

For circles, the relevant distance is arc distance. For intervals, ordinal distance. For grids, graph distance. For higher-tier manifolds, distances are estimated and uncertainty grows.

**CΩ: Control Identifiability.** This measures whether intervention directions in the observation space map to local, independent, predictable behavior changes. The protocol estimates the local pullback Jacobian from observation perturbations to behavior-space effects and evaluates rank and conditioning.

A full-rank, well-conditioned Jacobian means independent local directions remain independently controllable. A low-rank or ill-conditioned Jacobian means intervention effects are coupled or unstable.

The multiplicative form is intentionally strict. If any component is zero, SO is zero. A structurally observable channel must recover the shape, the distances, and the local control interface.

The form is not meant to claim that multiplication is the only possible aggregation. It encodes the dependency: full structural recovery fails when any required component fails.

## 5. Targeted Diagnosis

The diagnostic value comes from the component vector, not only the product.

A channel with scores [0.2, 0.9, 0.9] preserves metric and control but destroys topology. It may steer locally but along the wrong global structure.

A channel with [0.9, 0.2, 0.9] preserves topology and control but distorts distances. It may reach the right class of path while miscalibrating effort.

A channel with [0.9, 0.9, 0.2] sees the geometry but lacks a usable intervention interface. It may be excellent for description and weak for control.

A channel with [0.5, 0.5, 0.5] is moderately informative and moderately unreliable. It may support qualitative inspection but not high-confidence intervention.

This is more useful than a single “good/bad” score.

Interpretability often treats observation quality as scalar because its metrics are scalar: probe accuracy, reconstruction error, sparsity, explanation score. Structural Observability treats observation quality as structured. It asks where the channel fails.

That is the practical function of the metric: not just ranking, but diagnosis.

## 5.1 Structural Abstraction Tomography

Structural Observability defines what must be preserved. Structural Abstraction Tomography defines one diagnostic way to inspect whether the observer frame is preserving enough structure to be worth further study.

In the current repo, SAT is not a slogan. It is an implemented diagnostic chain around cyclic concept families:

1. abstraction decomposition over pairwise structure under declared candidate frames;
2. a tomography atlas that aggregates decomposition rows into scalar observer summaries;
3. layer profiles that expose where frame compatibility appears, weakens, or changes;
4. pattern catalogs that label stable frames, transitions, emergence, flattening, ambiguity, and residual structure;
5. transition matrices that track pattern sequences, volatility, entropy, and onset behavior;
6. OSTR, the Open-Set Tomology Registry, which records known compatibility, mixed compatibility, low-margin ambiguity, novelty candidates, and insufficient evidence.

This matters because SO by itself is a score. SAT is the inspection surface around the score. It asks which frame produced the apparent structure, where the structure appeared, whether the pattern persisted, where it changed, and whether the evidence belongs in a known category or an open-set holding state.

That boundary is strict. SAT does not prove intrinsic model geometry. OSTR is not a final taxonomy of latent truth. The chain produces metadata-only diagnostic summaries that can guide review, baseline design, and future signature/fidelity datasets. It does not establish benchmark success, behavior alignment, arithmetic mechanisms, intervention validity, or steering safety.

The useful claim is narrower and stronger: structural observability needs a diagnostic substrate that can keep frame declarations, ambiguity, transition behavior, residuals, and novelty candidates visible. SAT is that substrate for the current cyclic diagnostics.

## 6. The Protocol

Computing SO requires discipline across all three components.

Topology Recoverability needs persistent homology, dimension-reduction choices fixed in advance, and bootstrap checks for stability.

Metric Recoverability needs a pre-specified distance definition, analytic where possible and estimated only where necessary. The resampling unit must respect concept and prompt structure.

Control Identifiability needs finite-difference or automatic-differentiation estimates of local behavior effects, with perturbation sizes calibrated to local curvature. Too small and the Jacobian estimate is noisy. Too large and it no longer measures local control.

The metric should be reported by layer, task, observation channel, and split. A single average SO can hide the layer where observability peaks or the concept region where control fails.

SO is not designed to be computed casually on arbitrary embeddings. It is a confirmatory metric for controlled evaluation.

## 7. What SO Does Not Establish

Structural Observability does not identify the concept by itself. A channel can recover a coherent manifold that is not the concept of interest. Semantic correspondence and causal validation remain separate requirements.

SO does not provide a universal threshold. A score that is acceptable for exploratory analysis may be inadequate for intervention. Thresholds depend on task, geometry, and tolerance for failure.

SO does not establish low Off-Manifold Energy. The coupling hypothesis predicts a relationship between SO and intervention quality, but the prediction must be tested. High SO is not proof of control.

SO is also computationally expensive. Persistent homology, geodesic estimation, and Jacobian analysis are not lightweight diagnostics. The metric is suited for offline evaluation and benchmark validation. Approximate proxies may be useful later, but they should not replace the confirmatory computation until validated.

The boundary is important: SO measures structural recoverability, not semantic truth, deployment readiness, or universal intervention quality.

## 8. The Implication: From Feature Evaluation to Structural Diagnosis

Structural Observability changes the question from “is this feature interpretable?” to “what structure did this observation channel recover?”

That is a more demanding question and a more useful one.

Feature-level evaluation can tell us that a channel found something human-readable. Probe evaluation can tell us that a concept is linearly separable. Reconstruction can tell us that the activation was approximated. None of these metrics tells us whether topology, metric geometry, and control identifiability survived observation.

SO makes the missing distinctions explicit.

For descriptive interpretability, topology and metric recovery may be enough.

For intervention, control identifiability becomes necessary.

For cross-channel comparison, the component scores explain why one channel outperforms another and where it fails.

The narrower claim is that seeing geometry and controlling geometry are different capabilities. The field currently conflates them because it lacks separate measurements. Structural Observability separates them.

The next experiment is whether the decomposition works: whether TΩ, MΩ, and CΩ are independently measurable, whether they diagnose the predicted failure modes, and whether their product predicts intervention quality better than any single component alone.

If the decomposition fails, that failure is informative. If it succeeds, interpretability gains a diagnostic language for the structures it currently treats as scalar observations.

---

## Appendix: Evidence-Class Summary

| Claim | Evidence Class | Key Sources |
|---|---|---|
| Linear separability does not entail geometry-respecting control | external-anchor | Sarfati et al. 2026 |
| Topology, metric, and control are jointly necessary for structural recovery | research-hypothesis | Program protocol v1 |
| Multiplicative decomposition encodes structural necessity | research-hypothesis | Program protocol v1 |
| Independent component failures produce different diagnoses | research-hypothesis | Program protocol v1 |
| Persistent homology supports topology validation | external-anchor | Cohen-Steiner, Edelsbrunner, Harer 2007; Naitzat et al. 2020 |
| Distance correlation measures metric recoverability | external-anchor | Székely, Rizzo, Bakirov 2007; Mantel test |
| Jacobian rank and conditioning motivate Control Identifiability | research-hypothesis | Program protocol v1; Sarfati et al. 2026 |
| Component scores enable targeted diagnosis | research-hypothesis | Program protocol v1 |
| Structural Abstraction Tomography provides implemented diagnostic infrastructure for cyclic observer-frame comparison | implemented-diagnostic-not-benchmark-claim | Repo SAT/tomology commands; OSTR contract |
| OSTR records open-set diagnostic statuses without upgrading evidence to benchmark or steering claims | implemented-diagnostic-not-benchmark-claim | Repo OSTR implementation; evidence map |
| G-M6 conditionality governs coupling claims | conditional | Program governance dashboard |

**Claim register entries:** Claims 019, 020, 021
**Prohibited language review:** No safety, compliance, product, or regulatory overclaims introduced.
**Boundary review:** Closing claim remains narrower than opening claim.
