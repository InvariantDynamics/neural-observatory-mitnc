# Projection Shadows: A Metric for Seeing Model Geometry

*Neural Geometry Notes — Essay 004 | Draft 2*

---

**Third-draft alignment note.** Recast Projection Shadow as frame-indexed: `PS_F(M)` rather than a generic projection penalty. Link it to Perceptual Shadow and the Shadow Map surface, while distinguishing implemented threshold-graph synthetic controls from stronger persistent-homology claims.

---

## 1. The Problem: Reconstruction Is Not Geometry

An observation channel can reconstruct activations well and still destroy the geometry of the concept those activations encode.

That is the measurement gap.

Interpretability has mature ways to evaluate reconstruction: mean squared error, sparsity, probe loss, activation fidelity, downstream task accuracy. These are useful metrics. They measure whether an observation method preserves certain properties of the activation vector or supports a particular readout.

They do not measure whether the observation preserves topology, distances, or local neighborhoods.

Bhalla et al. sharpen this distinction. In the SAE dilution regime, a sparse autoencoder can achieve good reconstruction while spreading a concept manifold across many weakly activated features. The individual features may be interpretable. The reconstructed activation may be accurate. But the coherent geometric object — for example, the weekday circle — is no longer visible as a structure.

This is not a minor defect. If the purpose is geometric interpretability, reconstruction fidelity and geometric fidelity are different properties.

Projection Shadow is designed to measure the second property.

It asks a direct question: how much of the latent manifold survives the observation map?

## 2. The Object: The Observation Map

Every interpretability method creates an observation map.

A sparse autoencoder maps activations into sparse feature coefficients. A linear probe maps activations onto a trained direction or classifier boundary. A logit lens maps activations into vocabulary space. PCA maps activations into low-rank coordinates. Raw activation analysis maps activations into the full residual stream or layer space.

Each map produces a shadow of the underlying representation.

The shadow may be useful. It may be readable. It may compress the activation into a tractable view. But usefulness is not the same as geometric fidelity.

A faithful shadow preserves three things.

It preserves distances: concept points that are close on the latent manifold remain close in the observed shadow.

It preserves neighborhoods: local adjacency survives observation.

It preserves topology: connected components, loops, and voids are not destroyed or hallucinated.

A misleading shadow can preserve one of these and destroy the others. A projection can keep local neighborhoods while breaking the global loop. It can preserve rank-order distances while scrambling local adjacency. It can produce a clean feature list while fragmenting the manifold.

Projection Shadow evaluates the observation map itself: not the feature, not the plot, not the reconstruction, but the structural fidelity of the map from latent geometry to observed geometry.

## 3. Three Ways a Shadow Can Mislead

Projection Shadow decomposes the failure into three measurable modes.

**Distance distortion.** The shadow changes the metric structure. Points that are close on the latent manifold appear far apart, or distant points appear close. Low-rank projections are vulnerable to this when directions of high variance do not align with intrinsic geodesic structure.

**Neighborhood collapse.** The shadow scrambles local adjacency. The global arrangement may look plausible, but nearest neighbors are not preserved. For intervention, this is especially damaging because local moves become unreliable.

**Topology destruction.** The shadow changes the shape. A circle becomes a line. A connected component fractures. A loop disappears. A void appears where none exists. This can happen even when local distances look acceptable. A circle can be cut and unfolded with only a localized metric defect, but the topology has changed.

These failures are not merely theoretical. SAE dilution produces fragmented geometry. Architecture choices constrain what structures are discoverable. Visualization can make topology appear persuasive without validating it. Linear projections can flatten cyclic structure while preserving enough variance to look successful.

The important point is that no single proxy captures all three failures.

Reconstruction error can be low while topology is destroyed.

Probe accuracy can be high while neighborhoods are scrambled.

Aesthetic coherence can be high while metric structure is wrong.

Projection Shadow exists because geometric fidelity needs its own metric.

## 4. The Metric

Projection Shadow combines three components:

1. intrinsic-distance correlation,
2. neighborhood preservation,
3. topology agreement.

**Intrinsic-distance correlation** compares pairwise geodesic distances on the latent manifold with pairwise distances on the observed shadow. For Tier 1 tasks, the latent distances are known analytically: arc distance for circles, ordinal distance for intervals, graph distance for grids. For higher tiers, distances are estimated from dense activation samples using graph geodesics or diffusion methods.

The protocol uses rank correlation because preserving order often matters more than preserving a particular linear scale. A channel that applies a monotone distortion may still retain useful metric information. A channel that scrambles rank order does not.

**Neighborhood preservation** measures whether local structure survives. For each point, compute its k-nearest neighbors on the latent manifold and ask how many remain neighbors in the observed shadow. The choice of k is task-dependent: k = 2 captures immediate adjacency on a seven-point circle; denser manifolds require larger neighborhoods.

This component detects local failures that global distance correlation can miss.

**Topology agreement** measures whether the observed shadow has the same topological features as the reference structure. The protocol uses persistent homology to compare persistence diagrams and converts their distance into a normalized agreement score. For known-geometry tasks, Betti number checks are direct: weekdays and months should produce one connected component and one loop; letters and ages should produce one connected component and no loop.

The components are combined as a pre-specified weighted score. The default weights give substantial weight to local and topological structure, because those are often the structures linear observation channels destroy. The weights are not tuned after seeing results.

Projection Shadow is therefore a cross-channel ranking metric. Raw activations, SAE feature spaces, grouped SAE atoms, probes, logit projections, and field probes can all be scored on the same task.

The result is not “this channel is interpretable.”

The result is “this channel preserves this much of the geometry.”

## 5. The Protocol

Projection Shadow is vulnerable to inflated scores if the protocol is loose.

The reference manifold must be defined before evaluation. For Tier 1 tasks, this is straightforward: a weekday circle, a month circle, a letter interval, an age interval. For Tier 2 and Tier 3 tasks, the reference is estimated and must pass validation checks before being used as ground for PS computation.

Subsampling must be controlled. Persistent homology can be computationally expensive, especially in high-dimensional activation spaces. The protocol uses dimension reduction and landmark methods where needed, but these choices must be fixed before cross-channel comparisons.

Uncertainty must be reported. Projection Shadow is a point estimate over finite prompts, templates, seeds, and exemplars. The protocol uses cluster-aware bootstrap intervals rather than resampling individual prompts as if they were independent. Prompt variants are nested observations, not independent units.

Cross-channel comparison must use the same concept set, layer set, split, and reference geometry. Otherwise differences in PS can reflect experimental setup rather than observation quality.

Negative controls are required. Random projections and shuffled activations should not receive high PS. Flat concept controls should not make geometry-aware methods look better when curvature is absent. A metric that performs well on positives but fails controls is not validated.

These constraints are not procedural decoration. They are what make the number interpretable.

## 6. What Projection Shadow Does Not Establish

Projection Shadow measures geometric fidelity. It does not measure everything.

A high-PS channel may preserve geometry but be impractical for intervention. It may be too high-dimensional, too expensive, or too sensitive to hyperparameters.

A high-PS channel may preserve the wrong structure if the reference manifold is misidentified. PS evaluates fidelity relative to the specified object; it does not determine whether that object is the right concept without separate semantic and causal validation.

A high-PS channel does not establish low intervention cost. That is the coupling hypothesis, and it must be tested. Structural Observability adds control identifiability because geometric visibility and controllability can diverge.

A low-PS channel is not useless. It may support classification, reconstruction, or qualitative inspection. It is only weak for the specific purpose of recovering geometry.

These boundaries matter because the metric is meant to discipline claims, not inflate them.

Projection Shadow is not a universal score of interpretability. It is a metric for one question: how faithful is the observed shadow to the latent geometry?

## 7. The Implication: Beyond Reconstruction-Only Evaluation

If Projection Shadow validates, interpretability practice changes in a specific way.

Observation channels can no longer be evaluated only by reconstruction error, sparsity, or probe accuracy when the claim is geometric.

A sparse autoencoder with excellent reconstruction and low Projection Shadow is not a geometric success. It is a clean view of a distorted shadow.

A probe with high classification accuracy and low Projection Shadow is not evidence that the concept geometry has been recovered. It is evidence that the concept can be separated for the purpose of classification.

A visualization with an attractive ring and low topology agreement is not a topology result. It is a picture.

The practical use of PS is ranking. Given a concept, a layer, and candidate observation channels, compute which channel preserves the geometry most faithfully. That ranking can then be tested against Off-Manifold Energy under matched-budget interventions.

The narrower claim does not depend on the coupling hypothesis. Interpretability needs a metric for geometric fidelity. Reconstruction measures one property. Projection Shadow measures another. Both matter. The field has over-indexed on the first because it has lacked the second.

The next experiment is whether PS correctly ranks observation channels on tasks where the answer is known. If it cannot distinguish faithful from misleading shadows on a weekday circle, it should not be used on harder domains. If it can, the program earns the next test: whether better shadows predict better control.

---

## Appendix: Evidence-Class Summary

| Claim | Evidence Class | Key Sources |
|---|---|---|
| Reconstruction fidelity and geometric fidelity can diverge | external-anchor | Bhalla et al. 2026; SAEBench |
| SAEs can fragment manifolds in dilution regime | external-anchor | Bhalla et al. 2026 |
| SAE architecture constrains geometric discoverability | external-anchor | Hindupur et al. 2025 |
| Distance distortion, neighborhood collapse, and topology destruction are dominant failure modes | research-hypothesis | Program protocol v1 |
| Persistent homology supports robust topology comparison | external-anchor | Cohen-Steiner, Edelsbrunner, Harer 2007; Naitzat et al. 2020 |
| PS enables cross-channel comparison | research-hypothesis | Program protocol v1 |
| High PS predicts lower OME only conditionally | research-hypothesis, H2 | Program protocol v1 |
| PS is bounded to geometric fidelity | boundary statement | Editorial protocol |

**Claim register entries:** Claims 016, 017, 018
**Prohibited language review:** No safety, compliance, product, or regulatory overclaims introduced.
**Boundary review:** Closing claim remains narrower than opening claim.
