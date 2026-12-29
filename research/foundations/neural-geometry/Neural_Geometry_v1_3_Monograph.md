# Neural Geometry for Structural Neural Observability
## Scientific Monograph v1.3-alpha

**Date:** 2026-05-13  
**Classification:** Research Protocol — Not a product specification, regulatory submission, or commercial plan  
**Canonical Control:** 00_canonical_control_layer.md v1.3-alpha

---

## Abstract

Neural networks encode concepts as low-dimensional geometric manifolds in activation space. This program establishes that observability and intervenability are coupled properties of those manifolds: well-recovered geometry enables precise, local steering with minimal off-manifold excursions; poorly recovered geometry produces degraded fluency and unpredictable behavior.

We define four metrics — Projection Shadow (PS), Structural Observability (SO), Local Geodesic Distortion (LGD), and Off-Manifold Energy (OME) — and test two confirmatory hypotheses (H1, H2) under a four-way cross-fitting protocol with cluster-aware inference. Ten long-horizon research questions (RQ1–RQ10) structure the broader agenda.

This version removes commercial and product material, freezes the statistical protocol, adds a local-first validation track, and defines a Horizon Model-DSSM translation layer as engineering substrate only. Horizon results do not count toward H1/H2.

---

## 1. Scientific Foundation

### 1.1 The Isometry Result

Wurgaft et al. (2026) demonstrated a scaled isometry between activation manifolds and behavior manifolds across cyclic, sequential, graph-structured, and world-model tasks, with geodesic distances correlating at r = 0.85 to 0.96. The isometry is causal: optimizing for paths along the behavior manifold recovers activation trajectories that trace the curvature of the representation manifold.

Engels et al. (ICLR 2025) discovered circular features for days of the week and months in GPT-2 and Mistral 7B, with intervention experiments confirming causal activity in modular arithmetic. These circles are not linear directions; they are 1-dimensional manifolds with topology S¹.

Feucht et al. (2026) extend the neural geometry literature from representation geometry to computational geometry. Whereas Engels et al. establish that cyclic concepts such as weekdays and months can be represented circularly, Feucht et al. report that Llama 3.1 8B may not compute over those cyclic concept manifolds directly. In addition-like cyclic reasoning tasks, the model appears to convert the concept into a numerical representation, compute a base-10 sum using Fourier features, and then map the intermediate sum back into the cyclic concept space. This result forces a distinction between the geometry of concept representation and the geometry of the computation performed over that representation.

### 1.2 Why Geometry Emerges

Four convergent mechanisms:

1. **Symmetry constraints** (Karkada et al.): translation symmetry in co-occurrence statistics analytically determines circular structure. Month representations are robust to removing co-occurring sentences because collective structure is controlled by a continuous latent variable.

2. **Constructive interference** (Prieto et al.): in Bag-of-Words Superposition, correlated features produce constructive interference. Cyclic correlations in WikiText drive leading PCs to form circles.

3. **Frequency thresholds** (Merullo et al.): linear representations reliably form when subject-object pairs co-occur ≥1,000–2,000 times.

4. **Metric geometry** (Modell et al.): cosine similarity encodes intrinsic geometry through shortest on-manifold paths.

### 1.3 The Coupling Hypothesis

Observability and controllability are coupled. If a concept's geometry is well-recovered from an observation channel, geometry-respecting control is more precise. If recovery is poor, linear control produces "teleportation" through low-density regions.

This motivates the metric stack.

### 1.4 Computational Manifolds

**Definition: Computational Manifold.** A computational manifold is a latent geometric structure used by a model to perform an intermediate algorithmic operation. It may differ from the semantic or concept manifold of the task. For example, a month concept may be represented as an S¹ concept manifold, while the addition operation over month offsets may occur in a base-10 Fourier computational manifold.

**Boundary condition: manifold mismatch.** The manifold visible at a concept-token position may not be the manifold used at a computation-token position. H1/H2 analyses must therefore specify layer, token position, hook point, and whether the tested manifold is a concept manifold, behavior manifold, or computational manifold.

---

## 2. Metric Definitions

### 2.1 Projection Shadow (PS)

PS measures structural fidelity of an observation map π: A → O.

Given activations {a_i} ⊂ R^d and behavior distances D_B(i,j):

1. Project: o_i = π(a_i) ∈ R^k (k=2 via PCA or Isomap)
2. Compute activation distances D_A(i,j) = ||o_i - o_j||
3. PS = dCor(D_A, D_B), distance correlation

PS ∈ [0,1]. PS > 0.8 indicates faithful recovery for cyclic manifolds.

### 2.2 Structural Observability (SO)

SO = Σ_{i=1}^k λ_i / Σ λ_i, variance explained by top k PCs, with topology validation via persistent homology.

For S¹, expected Betti numbers β = [1,1,0]. SO > 0.85 with correct β indicates observable manifold.

### 2.3 Local Geodesic Distortion (LGD)

LGD = std( { ||a_i - a_j|| / D_B(i,j) : j ∈ kNN(i) } )

Measures local stretching. Low LGD (<0.2) indicates metric preservation.

### 2.4 Off-Manifold Energy (OME)

For steered activation s and manifold M:

OME(s) = min_{m∈M} ||s - m||_2

Cumulative OME along a trajectory predicts fluency degradation.

---

## 3. Confirmatory Hypotheses

**H1 (Shadow Coupling):** PS and SO predict OME
- H1a: dCor(PS, OME) < 0 with Bonferroni-corrected p < 0.025
- H1b: dCor(SO, OME) < 0 with Bonferroni-corrected p < 0.025
- Unit of inference: cluster (concept×exemplar×template×seed)
- Test: cluster-aware permutation, 10,000 permutations

**H2 (Geodesic Advantage):** Geodesic steering < linear steering OME on curved tasks
- Tasks: weekdays (S¹), months (S¹)
- Test: paired cluster permutation, one-sided p < 0.05 per task, both must pass
- Negative controls: letters, ages must show no advantage (p > 0.1)
- Caution: for cyclic reasoning tasks, geodesic steering must be evaluated at the manifold and layer actually used by the intervention. If steering is performed at a layer where the model uses a base-10 computational manifold rather than the native cyclic concept manifold, a failure of concept-period geodesic steering may reflect manifold mismatch rather than failure of geometric steering.

Both hypotheses tested on Split C, replicated on Split D.

---

## 4. Research Questions RQ1–RQ10

*Formerly H1–H10 in v1.0, renamed per v1.3 to avoid confusion with confirmatory H1/H2.*

**RQ1:** Layerwise observability peaks predict optimal steering layers  
**RQ2:** Shadow-coupling generalizes across topology classes  
**RQ3:** Circular manifolds (S¹) show strongest PS→OME coupling  
**RQ4:** Grid manifolds (T²) require higher intrinsic dimension for SO  
**RQ5:** Tree manifolds require TDA methods, not PCA  
**RQ6:** Intervention ranking: geodesic < tangent < linear < random  
**RQ7:** Behavior-pullback interventions minimize OME  
**RQ8:** Context length modulates SO peak location  
**RQ9:** Domain transfer: phylogenetic and epigenomic manifolds  
**RQ10:** Cross-model transfer of manifolds (post-G-M6, G-M9 scope)

**E8:** Concept-manifold vs. computational-manifold separation during cyclic reasoning. This exploratory experiment compares native concept-period circles against base-10 Fourier computational planes around the relevant addition layer and late output-concept layers. It does not affect G-M6.

RQ1–RQ10 are exploratory, not gating.

---

## 5. Experimental Design

### 5.1 Four-Way Cross-Fitting

- **Split A (30%)**: metric training, manifold fitting
- **Split B (20%)**: calibration, hyperparameter selection
- **Split C (30%)**: primary evaluation (H1, H2)
- **Split D (20%)**: held-out replication

Splits are assigned at cluster level, never prompt level.

### 5.2 Cluster Unit

cluster_id = hash(concept_family, exemplar, template_family, seed, checkpoint)

All resampling preserves cluster integrity. Prompt-level bootstrap is prohibited for EC-1 claims.

### 5.3 Tier 1 Benchmarks (Confirmatory)

| Task | Topology | Ground Truth | Negative Control |
|------|----------|--------------|------------------|
| Weekdays | S¹ | cyclic order | — |
| Months | S¹ | cyclic order | — |
| Letters | Linear | alphabetical | yes |
| Ages | Linear | numeric | yes |

Tier 2 and Tier 3 are exploratory.

### 5.4 Model Ladder (Local-First)

1. Synthetic oracle
2. GPT-2 small (124M)
3. Pythia 70M/160M/410M
4. TinyLlama 1.1B / Qwen 0.5B
5. Llama 3.1 8B (formal model)

70B-scale models are gated until G-M6 passes on 8B.

---

## 6. Statistical Methods (v1.3)

- **Distance correlation**: dCor for PS→OME, SO→OME
- **Permutation**: cluster-aware, 10,000 permutations, preserves hierarchical structure
- **Bootstrap**: hierarchical BCa, resamples clusters not prompts
- **Correction**: Bonferroni for H1a/H1b (α = 0.025 each)
- **Effect size**: report dCor, not Pearson r
- **Replication**: Split D must replicate direction and significance

All tests pre-registered with cluster manifest.

---

## 7. G-M6 Gate (Canonical)

G-M6 passes iff:

1. H1a passes (p_corrected < 0.025)
2. H1b passes (p_corrected < 0.025)
3. H2 passes on weekdays and months (both p < 0.05)
4. Negative controls pass (letters, ages p > 0.1)
5. Split D replicates all above

Failure: publish negative result, no commercial translation.

---

## 8. Local-First Validation

Before cloud spend, demonstrate:

- Synthetic circle: PS > 0.95, SO > 0.95
- GPT-2 weekdays: PS > 0.8 at layer 8-9, SO peak matches
- GPT-2 letters: PS < 0.3, no geodesic advantage
- Pythia scaling: SO peak shifts deeper with size

This harness proves machinery.

---

## 9. Horizon Model-DSSM Translation Layer

**Status:** Engineering substrate (EC-3), not scientific evidence for H1/H2

**Thesis:** Horizon implements an external DSSM pipeline for operational systems: latent-state estimation, pressure-field rendering, surrogate modeling, curvature visualization, basin forecasting. The neural geometry program tests whether an analogous DSSM can be constructed over model activations. Horizon is precedent and renderer, not proof.

**Mapping:**

| Horizon DSSM | Neural Geometry | Metric |
|--------------|-----------------|--------|
| Entity topology | Concept manifold M | Manifold estimation |
| Pressure surface -log p | OME field | OME |
| Curvature visualization | Local distortion | LGD |
| KAN surrogate | Shadow map | PS, SO |
| Gradient arrows | Tangent field | Geodesic steering |
| Forecast basin | Intervention outcome | OME forecast |

**Adapter:** Model-DSSM field frames are emitted only after research contracts satisfied, with simulation_only=true, full traceability to split manifest.

**Evidence class:** Horizon results demonstrate engineering capacity only. They do not validate neural PS/SO/LGD/OME and do not alter G-M6.

---

## 10. Limitations and Non-Claims

- This is a research protocol, not a product
- No safety certification, no regulatory approval
- Results are model-specific until G-M9
- Horizon visualization does not imply causal validation
- All claims conditional on passing G-M6

---

## Appendix A: Metric Implementation

See projection_shadow.py for reference implementation. Formal definitions use distance correlation, persistent homology for topology, and Isomap for geodesic estimation.

---

## Appendix B: Artifact Contracts

Activation shards, behavior distributions, metric bundles, and gate reports must include:
- cluster_manifest_hash
- split_role
- hook_point
- normalization
- statistical_metadata (permutation_count, correction, alpha)

Until validators implemented, artifact_contracts.py is reference only, not frozen.
