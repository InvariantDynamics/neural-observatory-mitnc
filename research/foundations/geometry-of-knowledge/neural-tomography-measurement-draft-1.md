# 5. Neural Tomography As Measurement Program

The previous sections defined knowledge replication as invariant-preserving reconstruction across substrates and derived the conditions required for such replication to occur. We now turn from definition to measurement. If knowledge is a structured geometry of distinctions, invariants, control affordances, and behavioral consequences, then the empirical problem is not simply to observe outputs or inspect representations. The empirical problem is to determine what geometry is present, what portion of that geometry is observable, what is distorted by observation, what survives transfer, and what becomes causally active in behavior.

This is the role of neural tomography.

Neural tomography is the measurement program for reconstructing latent knowledge geometry from partial observations. The term tomography is deliberate. In complex intelligent systems, the object of interest is rarely visible directly. We observe projections: activations, embeddings, gradients, probes, output distributions, perturbation responses, behavioral trajectories, explanations, institutional records, or ecological traces. Each projection preserves some relations and destroys others. A projection may preserve local neighborhoods while destroying global topology. A behavioral benchmark may preserve evidence of task success while hiding the internal geometry that produced it. A probe may reveal decodability while leaving causal use unresolved. A low-dimensional visualization may create a clean picture while warping the manifold it claims to display.

The problem, therefore, is not only interpretation. It is observability.

Existing methods already gesture toward this problem. Representational similarity analysis compares patterns of activity by their relational structure rather than by single-unit identity, while centered kernel alignment compares neural-network representations across layers and trained models in a way that is more robust than coordinate-level comparison. Manifold-learning methods such as Isomap made the preservation of geodesic structure central to nonlinear dimensionality reduction. Topological data analysis and persistent homology provide tools for estimating connected components, loops, holes, and other global features of high-dimensional data, and these methods have already been applied to neural-network layer representations and activation landscapes. Causal intervention methods such as activation patching also show why observation alone is insufficient: methodological choices in patching can produce different interpretability results, so causal claims require explicit intervention design rather than passive inspection.

The framework developed here does not replace these methods. It organizes them around a sharper question:

```tex
\text{Did the knowledge geometry survive?}
```

To answer this, we need a metric stack. A single metric cannot capture knowledge replication because replication is not a single property. It involves topology, metric structure, invariants, causal response, occupancy, dynamics, behavior, and recursive viability. The purpose of the metric stack is to make those dimensions observable and comparable.

This section introduces five core measurement objects:

```tex
PS, \quad SO, \quad LGD, \quad OME, \quad RF.
```

Projection Shadow measures how much latent structure survives a given observation channel. Structural Observability measures whether a family of observations is sufficient to reconstruct the knowledge geometry. Local Geodesic Distortion measures where the observation or transfer map warps the structure. Off-Manifold Energy measures the cost of moving a system away from its learned behavioral geometry. Replication Fidelity measures how well a target structure preserves a source structure across substrate transformation.

Together, these metrics turn knowledge replication into an empirical problem.

## 5.1 The Tomographic Setup

Let `K_i` be a knowledge structure in substrate `S_i`:

```tex
K_i =
(\mathcal{Z}_{K_i}, \Theta_{K_i}, d_{K_i}, I_{K_i}, C_{K_i}, \mu_{K_i}, \Phi_{K_i}).
```

Let `Q_i = \{q_{i1},q_{i2},\ldots,q_{in}\}` be a family of tomographic observation channels, where each channel maps some part of the internal system into an observable space:

```tex
q_{ik}: \mathcal{Z}_{K_i} \rightarrow Y_{ik}.
```

The observed image of the knowledge structure under channel `q_{ik}` is its tomographic shadow:

```tex
Y_{ik}^{K} = q_{ik}(\mathcal{Z}_{K_i}).
```

A family of tomographic shadows is then:

```tex
Y_i^{K}(Q_i)
=
\{q_{ik}(\mathcal{Z}_{K_i})\}_{k=1}^{n}.
```

The measurement problem is to estimate `K_i` from these shadows:

```tex
\widehat{K}_i = \mathcal{R}(Y_i^{K}(Q_i)),
```

where `\mathcal{R}` is a reconstruction procedure. The reconstruction may be geometric, topological, statistical, causal, dynamical, or hybrid. It may use point-cloud geometry, persistent homology, representational-similarity matrices, intervention responses, trajectory reconstruction, or cross-model alignment.

The central risk is that the reconstruction may be faithful to the shadow but not to the structure. This is the error that neural tomography is designed to expose. A shadow can be clean, stable, and predictive while still omitting the feature that matters. A two-dimensional projection of a circle can look like a line. A linearly decodable feature can be causally irrelevant. A benchmark can show competence while hiding manifold collapse. A target model can match source outputs while losing the geometry required for robust transfer.

Tomography therefore requires evaluating the observation channel itself. Before asking what the shadow reveals, we must ask what the shadow preserves.

## 5.2 Projection Shadow

Projection Shadow measures how faithfully an observation channel preserves the structure of a latent knowledge geometry. Given a knowledge structure `K_i` and an observation channel `q`, the Projection Shadow score is a function of the structural information retained in the observed image `q(K_i)`.

At the most general level:

```tex
PS(q,K_i)
=
\mathcal{P}
\left(
K_i,
q(K_i)
\right),
```

where `\mathcal{P}` measures preservation of relevant structural relations. A useful decomposition is:

```tex
PS(q,K_i)
=
w_{\mathrm{met}}P_{\mathrm{met}}
+
w_{\mathrm{nbr}}P_{\mathrm{nbr}}
+
w_{\mathrm{top}}P_{\mathrm{top}}
+
w_{\mathrm{inv}}P_{\mathrm{inv}}
+
w_{\mathrm{ctrl}}P_{\mathrm{ctrl}},
```

with

```tex
\sum_{\ell} w_{\ell}=1,
\qquad
w_{\ell}\geq 0.
```

Here `P_{\mathrm{met}}` measures preservation of pairwise or geodesic distances; `P_{\mathrm{nbr}}` measures preservation of local neighborhoods; `P_{\mathrm{top}}` measures preservation of topological features; `P_{\mathrm{inv}}` measures preservation of known invariants; and `P_{\mathrm{ctrl}}` measures preservation of intervention-response relations.

A metric-preservation term can be written as:

```tex
P_{\mathrm{met}}(q,K_i)
=
1 -
\mathbb{E}_{z,z' \sim \mu_{K_i}}
\left[
\left|
\frac{
d_{q(K_i)}(q(z),q(z'))
}{
\lambda d_{K_i}(z,z')+\varepsilon_0
}
-
1
\right|
\right],
```

where `\lambda` allows global rescaling and `\varepsilon_0` prevents instability near zero distance. This term asks whether distances in the observed shadow preserve distances in the latent structure.

A neighborhood-preservation term can be defined as:

```tex
P_{\mathrm{nbr}}(q,K_i)
=
\mathbb{E}_{z \sim \mu_{K_i}}
\left[
\frac{
|N_k^{K_i}(z) \cap q^{-1}(N_k^{q(K_i)}(q(z)))|
}{k}
\right],
```

where `N_k^{K_i}(z)` is the set of `k`-nearest neighbors of `z` in the latent geometry, and `N_k^{q(K_i)}(q(z))` is the set of nearest neighbors in the observed geometry. This measures whether local semantic or functional neighborhoods survive projection.

A topological-preservation term can be written using persistence diagrams:

```tex
P_{\mathrm{top}}(q,K_i)
=
\exp
\left(
-
d_B
\left(
\mathrm{Dgm}(K_i),
\mathrm{Dgm}(q(K_i))
\right)
\right),
```

where `d_B` is a bottleneck or Wasserstein-style distance between persistence diagrams. Persistent-homology methods are relevant here because they estimate features such as connected components and loops across scales rather than relying on a single arbitrary threshold; stability questions for persistence diagrams are a central part of applied topology.

The invariant-preservation term measures whether the observation channel retains the relations that the knowledge structure treats as stable:

```tex
P_{\mathrm{inv}}(q,K_i)
=
1 -
\sum_{\iota \in I_{K_i}}
w_{\iota}
\mathbb{E}_{z \sim \mu_{K_i}}
\left[
\ell_{\iota}
\left(
\iota(z),
\widehat{\iota}(q(z))
\right)
\right].
```

The control-preservation term measures whether intervention effects remain visible through the observation channel:

```tex
P_{\mathrm{ctrl}}(q,K_i)
=
1 -
\mathbb{E}_{z,u}
\left[
d_Y
\left(
q(\mathcal{I}_i(z,u)),
\widehat{\mathcal{I}}_Y(q(z),u)
\right)
\right].
```

A high Projection Shadow score means that the observation channel preserves the relevant geometry. A low score means that the channel is structurally destructive. Importantly, this does not mean the channel is useless. A destructive channel may still answer narrow questions. But it cannot support broad claims about the latent knowledge geometry.

Projection Shadow is therefore a diagnostic against overinterpretation. It asks whether the method used to observe the system is capable of preserving the structure that the investigator claims to have found.

## 5.3 Structural Observability

Projection Shadow evaluates a single observation channel. Structural Observability evaluates a family of observation channels. A knowledge structure may be invisible under one projection but recoverable under several. Neural tomography is rarely a one-view problem. It requires combining shadows.

Let `Q_i = \{q_{i1},\ldots,q_{in}\}` be an observation family. Structural Observability measures the extent to which `K_i` can be reconstructed from `Q_i(K_i)`:

```tex
SO(K_i,Q_i)
=
1 -
\inf_{\mathcal{R}}
D_{\mathrm{struct}}
\left(
K_i,
\mathcal{R}(Q_i(K_i))
\right).
```

This expression is idealized because the true `K_i` is often unknown. In benchmark settings, however, known geometries can be used to estimate observability. In empirical settings, one approximates `SO` through consistency across views, intervention validation, held-out trajectory prediction, recovery of known invariants, and cross-substrate alignment.

A useful decomposition is:

```tex
SO(K_i,Q_i)
=
SO_{\mathrm{top}}
\cdot
SO_{\mathrm{met}}
\cdot
SO_{\mathrm{inv}}
\cdot
SO_{\mathrm{ctrl}}
\cdot
SO_{\mathrm{dyn}}.
```

The multiplicative form is intentional. If topology is recoverable but causal response is not, the knowledge structure is not fully observable. If metric relations are recoverable but dynamics are not, the reconstruction is incomplete. If behavior is observable but the latent geometry is not, then the system may be evaluable but not structurally understood.

Structural Observability also has an identifiability interpretation. Recall the equivalence class:

```tex
[K_i]_{Q_i}
=
\{K_i' : q(K_i') \approx q(K_i)
\text{ for all } q \in Q_i\}.
```

If `[K_i]_{Q_i}` is large and contains structurally different candidates, then `SO` is low. If `[K_i]_{Q_i}` contains only structures equivalent to `K_i` under admissible transformations, then `SO` is high.

This distinction matters in artificial intelligence because many systems are behaviorally overdetermined and structurally underdetermined. A model can produce correct answers for many reasons. A benchmark can certify output competence without identifying the geometry that produced it. A linear probe can certify decodability without identifying whether the encoded distinction is used. A representation-similarity score can show alignment between layers or models without proving preservation of topology, causal affordance, or recursive transmissibility.

Structural Observability prevents these errors by forcing the investigator to report the strength of the measurement interface. It does not ask only, "What did we observe?" It asks, "What could this observation family have failed to distinguish?"

## 5.4 Local Geodesic Distortion

Projection Shadow and Structural Observability measure global preservation and reconstructability. Local Geodesic Distortion measures where the geometry is warped. It is a local diagnostic: it identifies regions where observation, projection, transfer, compression, or replication distorts the structure.

Let `h:\mathcal{Z}_{K_i}\rightarrow \mathcal{Z}_{K_j}` be an alignment map between source and target knowledge structures, or let `q:\mathcal{Z}_{K_i}\rightarrow Y` be an observation channel. For a point `z\in \mathcal{Z}_{K_i}`, define local geodesic distortion under map `h` as:

```tex
LGD_h(z)
=
\mathbb{E}_{z' \in N_r(z)}
\left[
\left|
\frac{
d_{K_j}(h(z),h(z'))
}{
\lambda_z d_{K_i}(z,z')+\varepsilon_0
}
-
1
\right|
\right],
```

where `N_r(z)` is a local neighborhood around `z`, and `\lambda_z` permits local rescaling.

For an observation channel `q`, the same idea becomes:

```tex
LGD_q(z)
=
\mathbb{E}_{z' \in N_r(z)}
\left[
\left|
\frac{
d_{q(K_i)}(q(z),q(z'))
}{
\lambda_z d_{K_i}(z,z')+\varepsilon_0
}
-
1
\right|
\right].
```

Low `LGD` means local geometry is preserved. High `LGD` means the map tears, folds, stretches, compresses, or reorders local neighborhoods.

This metric is important because knowledge failure is often local before it is global. A system may preserve a concept's broad topology while distorting one semantic region. It may understand most cases but collapse a critical boundary. It may preserve a theory's general structure while confusing an edge case. It may replicate a control policy but distort one basin of attraction. Global metrics can hide these failures.

Local Geodesic Distortion gives the paper a way to diagnose semantic drift. If a region of the target geometry has high `LGD`, then the target may generalize differently from the source in that region. If critical distinctions lie in a high-distortion region, replication fidelity is fragile. If high `LGD` aligns with high behavioral error, then geometric distortion has behavioral consequence.

A useful aggregate measure is:

```tex
\overline{LGD}_h
=
\mathbb{E}_{z\sim\mu_{K_i}}[LGD_h(z)].
```

But the local field itself is often more informative:

```tex
z \mapsto LGD_h(z).
```

The field identifies where knowledge replication failed. It is not enough to know that two structures differ. We need to know where the difference occurs, whether it touches critical distinctions, whether it affects causal affordances, and whether it predicts behavioral brittleness.

This is one reason manifold-learning and geodesic-preservation methods are conceptually important for neural tomography. Isomap's original motivation was to recover low-dimensional structure by estimating geodesic distances over a neighborhood graph rather than relying only on Euclidean distances in the ambient space. Neural tomography generalizes that concern: the relevant question is not just whether a manifold can be visualized, but whether the distances and pathways that make the knowledge structure operationally meaningful have survived observation or transfer.

## 5.5 Off-Manifold Energy

The previous metrics evaluate preservation, observability, and distortion. Off-Manifold Energy evaluates intervention.

If a knowledge structure induces a behavioral manifold, then interventions can either move the system along that manifold or push it away from it. Some interventions are natural: they modify the system while preserving its learned geometry. Others are violent: they force behavior by moving the system into regions unsupported by its own structure. A system may comply after such an intervention, but the behavior may be unstable, brittle, or non-generalizing.

Let `\mathcal{B}_{K_i}` be the behavior manifold induced by knowledge structure `K_i`. This manifold may be a set of trajectories, policies, state-action sequences, or response distributions:

```tex
\mathcal{B}_{K_i}
=
\{\tau : \tau \sim P_{S_i}(\tau \mid K_i)\}.
```

Let an intervention `u(t)` produce a trajectory `\tau_u(t)`. Define Off-Manifold Energy as:

```tex
OME(u;K_i)
=
\int_0^T
d_{\mathcal{B}_{K_i}}
\left(
\tau_u(t),
\Pi_{\mathcal{B}_{K_i}}(\tau_u(t))
\right)^2
dt,
```

where `\Pi_{\mathcal{B}_{K_i}}` is projection onto the behavior manifold and `d_{\mathcal{B}_{K_i}}` measures distance from the induced trajectory to the learned manifold.

In discrete form:

```tex
OME(u;K_i)
=
\sum_{t=0}^{T}
d_{\mathcal{B}_{K_i}}
\left(
\tau_u(t),
\Pi_{\mathcal{B}_{K_i}}(\tau_u(t))
\right)^2.
```

A low-`OME` intervention changes behavior while remaining close to the system's learned geometry. A high-`OME` intervention forces behavior by pushing the system into unsupported regions.

This metric matters for alignment, control, and knowledge replication. Suppose a target model produces the desired behavior after fine-tuning or prompting. The behavioral surface looks successful. But if the intervention has high Off-Manifold Energy, then the behavior may not be structurally integrated. It may depend on brittle constraints, memorized patches, or external pressure rather than on replicated knowledge geometry. Such behavior can fail under distribution shift because the system has not reconstructed the structure that would make the behavior self-stabilizing.

`OME` also distinguishes steering from understanding. A system can be steered into producing correct outputs without possessing the knowledge structure that would make those outputs robust. This is not a moral distinction; it is a geometric one. Steering changes a trajectory. Knowledge replication changes the manifold through which trajectories are generated.

A useful normalized version is:

```tex
\widetilde{OME}(u;K_i)
=
\frac{
OME(u;K_i)
}{
\mathbb{E}_{\tau \sim P_{S_i}(\tau \mid K_i)}
\left[
\sum_t d_{\mathcal{B}_{K_i}}
\left(
\tau(t),
\Pi_{\mathcal{B}_{K_i}}(\tau(t))
\right)^2
\right]
+
\varepsilon_0
}.
```

This compares intervention cost to the system's ordinary variation around its own behavior manifold. Interventions with `\widetilde{OME}` close to ordinary variation are structurally compatible. Interventions with very high `\widetilde{OME}` are structurally alien.

In the context of knowledge replication, `OME` answers a specific question:

```tex
\text{Does the target act through the replicated geometry, or is behavior being externally forced?}
```

If the target behaves correctly only under high-`OME` intervention, then replication is weak. If the target behaves correctly with low `OME`, and its internal geometry preserves the source's structure, then replication is stronger.

## 5.6 Replication Fidelity

Replication Fidelity is the composite measure that directly estimates whether a source knowledge structure `K_i` has replicated into a target structure `K_j`.

Recall the replication distance:

```tex
D_{\mathrm{rep}}(K_i,K_j;h_{ij})
=
\alpha_{\mathrm{top}}D_{\mathrm{top}}
+
\alpha_{\mathrm{met}}D_{\mathrm{met}}
+
\alpha_{\mathrm{inv}}D_{\mathrm{inv}}
+
\alpha_{\mathrm{ctrl}}D_{\mathrm{ctrl}}
+
\alpha_{\mathrm{occ}}D_{\mathrm{occ}}
+
\alpha_{\mathrm{dyn}}D_{\mathrm{dyn}}
+
\alpha_{\mathrm{beh}}D_{\mathrm{beh}}
+
\alpha_{\mathrm{rec}}D_{\mathrm{rec}}.
```

Replication Fidelity can then be defined as:

```tex
RF(K_i,K_j)
=
\exp
\left(
-D_{\mathrm{rep}}(K_i,K_j;h_{ij}^{*})
\right),
```

where

```tex
h_{ij}^{*}
=
\arg\min_{h_{ij}\in\mathcal{H}_{ij}}
D_{\mathrm{rep}}(K_i,K_j;h_{ij})
```

is the best admissible structural correspondence between source and target.

Equivalently, under normalization:

```tex
RF(K_i,K_j)
=
1-\widetilde{D}_{\mathrm{rep}}(K_i,K_j;h_{ij}^{*}).
```

High `RF` means that the target preserves the source geometry across the dimensions relevant to the domain. Low `RF` means that the target may have copied surface forms, matched outputs, or acquired partial competence, but the knowledge structure has degraded.

The measured version should be written with an observation index:

```tex
\widehat{RF}_{Q_i,Q_j}(K_i,K_j).
```

This notation is important. Replication Fidelity is never measured from nowhere. It is estimated through observation channels. A claim about replication fidelity should always be accompanied by a claim about observability. A high estimated `RF` under weak observation channels may be misleading. A low estimated `RF` under coordinate-sensitive channels may also be misleading. The responsible claim is not merely "the structures replicated." It is "given these observation channels, this much structure appears to have replicated, with this degree of observability."

This is the discipline that neural tomography adds. It makes the measurement interface part of the scientific claim.

## 5.7 Tomographic Consistency Across Views

A single shadow is insufficient. The same apparent structure should be tested across multiple observation channels. This gives rise to tomographic consistency.

Let `Q_i = \{q_1,\ldots,q_n\}`. Each channel yields a reconstruction:

```tex
\widehat{K}_i^{(k)}
=
\mathcal{R}_k(q_k(K_i)).
```

Tomographic consistency measures whether these reconstructed structures agree:

```tex
TC(K_i,Q_i)
=
1 -
\frac{1}{n(n-1)}
\sum_{a\neq b}
D_{\mathrm{struct}}
\left(
\widehat{K}_i^{(a)},
\widehat{K}_i^{(b)}
\right).
```

High tomographic consistency means that multiple shadows point to the same latent structure. Low consistency means that the inferred geometry depends strongly on the observation channel.

Low consistency is not necessarily failure. It may reveal that the system contains multiple overlapping structures, that different channels expose different scales, or that one channel is systematically distorting the geometry. But low consistency does prevent strong claims about knowledge replication until the disagreement is explained.

This is especially important when combining behavioral and internal evidence. A target system may show high behavioral similarity but low representational similarity. Or it may show high representational similarity but low causal alignment. Or it may show topological similarity but high local geodesic distortion in behaviorally important regions. Tomographic consistency provides a way to organize these mixed cases.

The ideal measurement program therefore does not seek one decisive view. It triangulates.

## 5.8 Causal Tomography

A geometry that can be observed but not intervened upon remains epistemically incomplete. Knowledge is not merely a pattern in representation space. It is a causally active structure. For this reason, neural tomography must include causal tomography.

Let `\mathcal{I}` be a family of interventions on internal states, representations, circuits, features, prompts, training examples, institutional procedures, or environmental inputs. An intervention produces a modified structure:

```tex
K_i^{u} = \mathcal{I}_u(K_i).
```

Causal tomography measures whether changes in the structure produce predicted changes in behavior:

```tex
CT(K_i,\mathcal{I})
=
1 -
\mathbb{E}_{u\sim\mathcal{I}}
\left[
D_{\tau}
\left(
P_{S_i}(\tau \mid do(K_i^u)),
\widehat{P}_{S_i}(\tau \mid do(K_i^u))
\right)
\right].
```

Here `\widehat{P}` is the trajectory distribution predicted from the reconstructed knowledge geometry. High causal tomography means that the reconstructed geometry is not only descriptive but interventionally predictive. It lets us anticipate what will happen when the structure is changed.

This is the point at which interpretability becomes control-relevant. A visualization that cannot predict intervention is weak evidence. A probe that cannot distinguish causal use from passive encoding is weak evidence. A structural reconstruction that predicts how the system changes under perturbation is stronger evidence.

Activation patching and related causal-intervention methods are relevant because they directly manipulate internal activations and measure behavioral effects. But those methods also require careful methodological control; recent work on activation patching emphasizes that choices of metrics and corruption methods can change interpretability conclusions. The lesson for this paper is general: causal tomography must specify the intervention class, the outcome measure, the alignment map, and the distortion tolerance.

In the replication setting, causal tomography asks whether source and target respond similarly to aligned interventions:

```tex
h_{ij}(\mathcal{I}_i(z,u))
\approx
\mathcal{I}_j(h_{ij}(z),\psi_{ij}(u)).
```

If this relation holds, then the target has not merely copied the source's geometry. It has preserved its control affordances.

## 5.9 Recursive Tomography

The final measurement problem is recursive. A knowledge structure becomes a robust replicator only if a replicated instance can participate in further replication. Measurement must therefore extend across generations.

Consider a replication chain:

```tex
K_0 \leadsto K_1 \leadsto K_2 \leadsto \cdots \leadsto K_n.
```

At each generation, estimate:

```tex
\widehat{RF}_{t,t+1}
=
\widehat{RF}(K_t,K_{t+1}).
```

The chain fidelity is:

```tex
RF_{\mathrm{chain}}(K_0,K_n)
=
\widehat{RF}(K_0,K_n),
```

while the path fidelity is:

```tex
RF_{\mathrm{path}}
=
\prod_{t=0}^{n-1}
\widehat{RF}(K_t,K_{t+1}).
```

The distinction matters. A chain may show acceptable adjacent transfer while accumulating long-range drift. Each generation appears locally faithful, but the final structure has lost the original geometry. This is common in cultural, institutional, pedagogical, and model-to-model transmission. Local imitation can hide lineage-level distortion.

Recursive tomography therefore measures not only whether `K_t` can produce `K_{t+1}`, but whether the lineage preserves its relevant invariants over repeated reconstruction.

A recursive failure occurs when:

```tex
D_{\mathrm{rep}}(K_0,K_n) > \epsilon_{\mathrm{lineage}},
```

even if

```tex
D_{\mathrm{rep}}(K_t,K_{t+1}) \leq \epsilon
```

for each adjacent step. This is the slow form of knowledge decay. It is not catastrophic at any single point. It is accumulated structural drift.

Recursive tomography is especially important for scientific, cultural, institutional, and artificial-intelligence systems. A theory that cannot be taught across generations is fragile. A model capability that cannot be distilled without distortion is fragile. An institutional routine that cannot survive personnel turnover is fragile. A behavior that cannot generate demonstrations sufficient for others to reconstruct it is not yet a robust knowledge replicator.

## 5.10 Measurement Protocol

The metric stack can be organized into a practical protocol.

First, identify the candidate knowledge structure `K_i`. This requires specifying the domain, the relevant distinctions, the expected invariants, the behavioral role, and the admissible transformation class. Without this step, the measurement problem is underspecified.

Second, select observation channels `Q_i`. These may include internal activations, embeddings, probes, representational-similarity matrices, trajectory data, perturbation responses, output distributions, explanations, or external records. Each channel should be treated as a projection, not as the structure itself.

Third, estimate Projection Shadow for each channel:

```tex
PS(q_k,K_i).
```

This evaluates which channels preserve which aspects of the geometry.

Fourth, estimate Structural Observability for the channel family:

```tex
SO(K_i,Q_i).
```

This determines whether the available observations are sufficient to support claims about the latent structure.

Fifth, reconstruct the source and target structures:

```tex
\widehat{K}_i = \mathcal{R}(Q_i(K_i)),
\qquad
\widehat{K}_j = \mathcal{R}(Q_j(K_j)).
```

Sixth, align the structures under an admissible correspondence:

```tex
h_{ij}^{*}
=
\arg\min_{h_{ij}}
D_{\mathrm{rep}}(\widehat{K}_i,\widehat{K}_j;h_{ij}).
```

Seventh, compute local distortion:

```tex
LGD_{h_{ij}^{*}}(z).
```

This identifies where replication is faithful and where it fails.

Eighth, perform causal interventions. Passive similarity is not enough. The structure must be perturbed, patched, ablated, translated, steered, or otherwise manipulated to determine whether it participates in behavior.

Ninth, compute Off-Manifold Energy for interventions and behavioral changes:

```tex
OME(u;K_i),
\qquad
OME(u;K_j).
```

This determines whether behavior is integrated into the learned geometry or forced from outside.

Tenth, compute Replication Fidelity:

```tex
\widehat{RF}_{Q_i,Q_j}(K_i,K_j).
```

Finally, test recursive viability by repeating the process over replication chains:

```tex
K_0 \leadsto K_1 \leadsto \cdots \leadsto K_n.
```

This protocol turns the abstract question of replication into a measurable sequence: observe, reconstruct, align, perturb, compare, and iterate.

## 5.11 What The Metric Stack Can And Cannot Prove

The metric stack does not provide omniscience. It cannot eliminate the fact that observation is partial. It cannot guarantee that all relevant invariants have been specified. It cannot reduce knowledge to a single scalar. It cannot avoid domain judgment in choosing weights, thresholds, or admissible transformations. It cannot prove that two systems are identical.

That is not its purpose.

Its purpose is to discipline claims about knowledge replication. It forces the investigator to state what structure is being measured, which observations preserve it, which distort it, which interventions validate it, and which behaviors depend on it. It replaces vague claims of "the model learned the concept," "the knowledge transferred," or "the behavior replicated" with more precise claims:

```tex
\text{This topology was preserved.}

\text{These metric neighborhoods were distorted.}

\text{These invariants survived transfer.}

\text{These intervention responses remained aligned.}

\text{These behaviors required high off-manifold forcing.}

\text{This lineage lost recursive fidelity after } n \text{ generations.}
```

That is the difference between interpretability as explanation and tomography as measurement.

The strongest use of the metric stack will be in benchmark systems where the latent geometry is partially known. Concept geometries such as cycles, grids, trees, modular rings, hierarchical taxonomies, physical state spaces, and controlled dynamical systems can provide ground-truth or semi-ground-truth structures. These systems allow the researcher to test whether a method recovers known topology, preserves geodesic relations, detects distortion, and predicts intervention effects.

Once validated on known geometries, the same metric stack can be applied to more complex systems where the latent structure is not fully known: language models, agents, biological neural populations, institutions, scientific communities, and cultural transmission systems.

## 5.12 From Measurement To Experiment

This section has defined neural tomography as the empirical bridge between knowledge geometry and knowledge replication. The key measurement objects are:

```tex
PS(q,K)
```

for the fidelity of individual observation channels,

```tex
SO(K,Q)
```

for reconstructability under a family of observations,

```tex
LGD_h(z)
```

for local distortion under observation or transfer,

```tex
OME(u;K)
```

for the cost of forcing behavior away from the learned manifold, and

```tex
RF(K_i,K_j)
```

for the fidelity of replication across substrates.

These metrics do not merely evaluate representations. They evaluate whether a knowledge structure has remained structurally, causally, and behaviorally intact under transformation.

The next step is experimental. A theory of knowledge replication must show how these metrics behave in systems where the answer is partly known and then extend them to systems where the answer is not. The experimental program should therefore begin with controlled geometries, move to model-to-model transfer, test perturbation and error thresholds, and finally examine recursive replication chains.

The governing question remains the same throughout:

```tex
\text{What survived the transformation?}
```

If only the output survived, then we have imitation.

If only the vehicle survived, then we have copying.

If the structure survived, then we have replication.

If the structure survived and can help produce future copies of itself, then we have a knowledge replicator.
