# Neural Geometry for Structural Neural Observability

## Executive Summary

A strong recent line of work argues that many model concepts are not best understood as single linear directions, but as low-dimensional geometric objects—circles, open curves, grids, cylinders, trees, and other structured manifolds embedded in activation space. The most direct current result is *Manifold Steering Reveals the Shared Geometry of Neural Network Representation and Behavior*, which fits manifolds both to internal activations and to output distributions, then shows that geodesic distances on the two spaces are tightly coupled, while straight-line interventions are comparatively poor proxies for concept structure. In that work, geometry-aware steering yields more natural output trajectories than linear steering across cyclic and sequential language tasks, in-context graph tasks, and a world-model setting. The surrounding research notes from urlGoodfireturn0search9 extend that intuition to world models, phylogeny in DNA models, and biomarker discovery in epigenomic models. citeturn11view0turn12view4turn14view1turn14view0turn11view1turn11view2turn11view3turn11view4

The best way to connect this to your Structural Neural Observability / Perceptual Shadows agenda is to treat “neural geometry” as the latent object, and “shadows” as a family of observable projections of that object: logits, probe families, SAE atom groups, local intervention effects, low-dimensional embeddings, and task-conditioned transition trajectories. Under that framing, the central research question becomes: **how much of the latent concept manifold is structurally observable from each view, and which intervention operators preserve that structure rather than breaking it?** Recent work on belief manifolds, linear field probes, causal inner products, and pullback geometry gives you the ingredients for a formal program rather than just a visualization story. citeturn21view2turn22view0turn11view10turn24view0

The practical recommendation is to build the program in three layers. First, use small and medium open models with known or constructible ground-truth geometries so that observability, topology recovery, and steering can be measured precisely. Second, define a metric stack that explicitly targets your language—Projection Shadow, Structural Observability, and Local Geodesic Distortion—rather than relying on UMAP pictures alone. Third, move to domain pilots where geometry matters more than single-feature sparsity: graph-structured in-context learning, belief-state inference, phylogeny, and epigenomic manifolds. This sequence is both scientifically cleaner and substantially cheaper than starting by training massive new SAE suites from scratch. citeturn31view0turn31view3turn29view0turn17view1turn21view2turn36view0turn36view3

The most important near-term scientific bet is this: **observability and intervenability are coupled properties of concept manifolds**. If a concept’s geometry is well recovered from a given shadow, then geometry-respecting control should be more precise, more local, and more robust; if it is poorly recovered, then linear control should show higher collateral damage and larger off-manifold excursions. That claim is directly testable and product-relevant. It is also where your existing work can become a distinctive contribution rather than a repackaging of current “activation steering” literature. citeturn14view1turn14view0turn24view0turn7search0

## Prioritized Annotated Bibliography

**Read first, in order**

1. **Wurgaft et al., 2026 — *Manifold Steering Reveals the Shared Geometry of Neural Network Representation and Behavior*.** This is the anchor paper for the whole program. It formalizes activation and behavior manifolds, uses Hellinger geometry for output distributions, tests approximate scaled isometry between the two spaces, and compares linear versus manifold steering on cyclic, sequential, graph, and world-model tasks. For your work, it is the clearest precedent for linking internal geometry to externally observable behavior. Public code was not apparent on the official paper or companion pages reviewed. citeturn11view0turn12view0turn14view1turn14view0

2. **Engels et al., 2024/2025 — *Not All Language Model Features Are One-Dimensionally Linear*.** This is the strongest predecessor showing that some concepts are irreducibly multi-dimensional. It discovers circular features for weekdays and months, links them to actual computation, and uses interventions to argue that the circles themselves are causally active. It is essential for arguing against a purely directional view of concepts. Code and data are noted on the arXiv landing page. citeturn35view0turn35view1turn35view2

3. **Park et al., 2025 — *ICLR: In-Context Learning of Representations*.** This paper is the best benchmark source for context-induced geometry. It shows that LLMs can reorganize internal representations around graph structure specified by random-walk exemplars, with a sudden shift toward in-context geometry as context length grows. It is ideal for your “shadow” framing because the geometry is known by construction. citeturn17view1

4. **Sarfati et al., 2026 — *The Shape of Beliefs*.** This is arguably the cleanest “Perceptual Shadows” adjacent paper. It studies prompt-conditioned belief manifolds over interpretable latent variables, shows that these representations are curved, and tests field-aware interventions against naive linear steering. It provides a controlled posterior-manifold setting where observability can be defined rigorously. citeturn21view2

5. **Park, Choe, and Veitch, 2024 — *The Linear Representation Hypothesis and the Geometry of Large Language Models*.** Keep this close because it sharpens the counter-position. It formalizes linear representation through counterfactuals and argues that probe and steering geometry depends on a causal, non-Euclidean inner product. For your program, this is important not because it disproves manifolds, but because it tells you what a fair linear baseline actually is. Code is linked on the arXiv landing page. citeturn22view0turn22view2

6. **Hindupur et al., 2025 — *Projecting Assumptions: The Duality Between Sparse Autoencoders and Concept Geometry*.** This paper shows that SAE architecture encodes assumptions about what kinds of concepts can be seen. That is extremely relevant to observability: an observation mechanism is not neutral. This is the best theoretical bridge between your “shadow” language and current interpretability tooling. The arXiv landing page does not specify a public code release in the abstract block. citeturn17view0

7. **Bhalla et al., 2026 — *Do Sparse Autoencoders Capture Concept Manifolds?*** This is one of the most directly relevant new papers. It distinguishes global subspace capture from local tiling capture and introduces the idea of “dilution,” where manifold structure is fragmented across SAE features. This matters because it predicts exactly when perceptual shadows from SAEs will mislead you. citeturn23view0turn23view1

8. **The accompanying notes from urlGoodfireturn0search9.** The posts on *The World Inside Neural Networks*, *Steering Along Manifolds to Control Neural Networks*, *Finding the Tree of Life in Evo 2*, and *Using Interpretability to Identify a Novel Class of Alzheimer’s Biomarkers* are worth reading alongside the papers because they contain unusually concrete examples of curved representation manifolds, graph geodesics over phylogeny, and domain transfer from model geometry to scientific hypothesis generation. The phylogeny and biomarker pieces are particularly valuable as templates for domain-specific productization. citeturn11view1turn11view2turn36view0turn36view1turn36view2turn36view3

**Read next for methods and baselines**

9. **Cunningham et al., 2023 — *Sparse Autoencoders Find Highly Interpretable Features in Language Models*.** Foundational SAE paper: strong for feature recovery under superposition, but still fundamentally direction-centric. Read it as the best linear-feature baseline, not as the final ontology for concepts. citeturn30view0turn30view1

10. **Gao et al., 2024 — *Scaling and Evaluating Sparse Autoencoders*.** Important for engineering realism. It introduces k-sparse AEs, evaluation metrics for feature quality, and reports a very large 16M-latent run on GPT-4 activations over 40B tokens. It also makes clear why you should avoid large bespoke SAE training in the MVP phase unless it directly answers a core hypothesis. citeturn29view0turn29view3

11. **Lieberum et al., 2024 — *Gemma Scope*.** A practical accelerant, not just a paper. It releases JumpReLU SAEs across many layers of Gemma 2 models and therefore removes a lot of up-front compute cost for your first observability experiments. citeturn31view3turn31view4

12. **Biderman et al., 2023 — *Pythia*.** This is the best controlled model family for developmental and scaling analyses because it offers 16 models, identical data order, and 154 checkpoints per model. If your observability metrics are real, they should show predictable changes across training checkpoints and scale. citeturn31view0

13. **Turner et al., 2023/2024 — *Steering Language Models With Activation Engineering*.** This is the canonical linear steering baseline. It shows that simple activation additions can steer sentiment and topic and preserve some off-target task performance, but it gives you exactly the kind of straight-line operator that geometry-aware methods should beat. citeturn32view0

14. **Zou et al., 2023/2025 — *Representation Engineering*.** Useful because it places population-level representations—not neurons or circuits—at the center of control and monitoring. That is philosophically very close to your intended program. It is also a strong baseline for “field” or “atlas”-style observability. Code is linked on the arXiv page. citeturn32view2turn32view3

15. **Da Silva et al., 2025 — *Steering off Course*.** Include this early to avoid self-deception. It finds broad brittleness across multiple steering methods and many models, and should be treated as a standing warning that positive steering results often overfit tasks, models, or evaluation assumptions. citeturn7search0turn7search4

16. **Xu et al., 2026 — *Why Steering Works*.** Valuable because it reframes steering through a preference–utility tradeoff and explicitly invokes an activation-manifold perspective: stronger control improves target preference while utility declines when interventions leave the valid-generation manifold. That is directly aligned with what your metrics should detect. citeturn24view0turn24view1

**Keep nearby for geometry, topology, and validation**

17. **Shao et al., 2017 — *The Riemannian Geometry of Deep Generative Models*.** Classic geodesic and parallel transport paper. Essential for thinking about intrinsic distance, analogies, and controllability on learned manifolds. citeturn25view0turn25view1

18. **Arvanitidis et al., 2017 — *Latent Space Oddity*.** Strong motivation for pullback metrics and distortion-aware distances; especially important if you want to move beyond Euclidean geometry in latent or probe spaces. citeturn34view0

19. **Arvanitidis et al., 2022 — *Pulling back information geometry*.** This is the cleanest bridge from decoder distributions to latent-space metric structure. It matters because behavior-space observability often lives naturally on probability manifolds rather than Euclidean spaces. citeturn11view10

20. **McInnes et al., 2018/2020 — *UMAP*.** Use it only for visualization. It is theoretically grounded in Riemannian geometry and algebraic topology and often preserves more global structure than t-SNE, but it should not be your evidentiary basis for topology claims. citeturn26view0

21. **Tenenbaum et al., 2000 — *Isomap*; Coifman and Lafon, 2006 — *Diffusion Maps*.** These are the canonical classical baselines for recovering intrinsic geometry from nonlinear data. They are especially important if you want to show that a neural-geometric pipeline adds value beyond standard manifold learning. citeturn1search11turn1search6

22. **Ballester et al., 2023/2024 — *Topological Data Analysis for Neural Network Analysis*.** Best survey for neural-network TDA. It is the strongest justification for using persistent homology and Mapper as topology validators rather than one-off curiosities. citeturn28view0

23. **Edelsbrunner et al., 2002 — *Topological Persistence and Simplification*; Singh et al., 2007 — *Mapper*.** These are the primary topology-validation references. Use them to justify barcode- and graph-based evidence when you claim circles, loops, branches, or stratified structures. citeturn19search0turn19search5

24. **Kim et al., 2017/2018 — *TCAV*.** Still useful as an interpretable concept-readout baseline, especially for domain models. In your program it is less a final method than a contrast class for “single-direction concept importance” versus manifold-aware observability. citeturn33view0

## Synthesis Matrix

| Core source | Manifold type | Main methods | Models / datasets | Main claim | Main limitation / reproducibility note |
|---|---|---|---|---|---|
| Wurgaft et al. 2026 citeturn11view0turn12view0turn14view1turn14view0 | Circle, open curve, grid, cylinder, 1D physical manifold | PCA to 64D, cubic splines, thin-plate splines, Hellinger embedding, geodesic distances, MDS, pullback optimization | Llama 3.1 8B; LM reasoning tasks; in-context graph tasks; world model | Representation and behavior manifolds are approximately isometric; on-manifold steering is more natural than linear steering | Excellent benchmark design; official pages reviewed did not surface public code |
| Engels et al. 2024/2025 citeturn35view0turn35view1 | Circle / multi-dimensional feature manifolds | SAE-based discovery, intervention experiments | GPT-2, Mistral 7B, Llama 3 8B | Some concepts are irreducibly multi-dimensional and causally used in computation | Discovery still depends on an SAE pipeline; code/data available |
| Park et al. 2025 ICLR citeturn17view1 | Graph, grid, cylinder | Random-walk graph task, representation analysis versus context length | LLM graph tracing prompts | In-context examples can reorganize pretrained representations around novel graph structure | Synthetic task; context-length dependence is critical |
| Sarfati et al. 2026 citeturn21view2 | Smooth 2D belief manifolds over posterior parameters | PCA, linear field probes, manifold interpolation, linear versus field-aware steering | Llama 3.2 on numeric time-series inference | Beliefs are curved manifolds; field-aware steering preserves intended belief family better than naive linear steering | Controlled toy posterior domain, not open-world semantics |
| Park–Choe–Veitch 2024 citeturn22view0turn22view2 | Linear concept spaces under causal metric | Counterfactual formalization, causal inner product, probe/steering analysis | LLaMA-2 | Linear representation claims depend on the right inner product; steering and probing are metric-sensitive | Best linear baseline, not a manifold-discovery method; code linked |
| Hindupur et al. 2025 citeturn17view0 | Concept-geometry framework rather than one fixed manifold type | Bilevel SAE analysis across toy, semi-synthetic, naturalistic settings | Multiple controlled and naturalistic datasets | SAE architecture determines what concepts can be seen | Crucial theory paper; code status not specified in abstract block |
| Bhalla et al. 2026 citeturn23view0turn23view1 | Low-dimensional concept manifolds; global versus local capture | Theoretical framework for manifold capture by SAEs | LLM representations | SAEs capture manifolds either globally or locally; many runs enter a fragmented “dilution” regime | Very relevant and very recent; public release status not obvious from landing page |
| Gao et al. 2024 citeturn29view0 | Sparse feature decomposition | k-sparse AEs, feature-quality metrics, scaling laws | GPT-4 activations and open-source models | SAE quality improves with scale; comprehensive suites are expensive but practical with the right design | Engineering-heavy, not geometry-first; useful as compute baseline |
| Shao et al. 2017 citeturn25view0turn25view1 | Riemannian latent/data manifolds | Geodesics, parallel transport | Deep generative models on images | Intrinsic distance and transport can be computed on learned manifolds | Curvature in those image models was often near-zero, so geodesics may not differ much from straight lines there |
| Arvanitidis et al. 2022 citeturn11view10 | Pullback information geometry | Fisher-Rao pullback metrics | Decoder distributions / latent variable models | Latent geometry can be induced directly from decoder distribution families | More generative-model-centric than LLM-centric, but conceptually very important |
| Turner et al. 2023/2024 citeturn32view0 | Linear direction in activation space | Activation Addition | LLaMA-class and OPT-class models | Lightweight inference-time control can work surprisingly well | Exactly the baseline your geometry-aware methods must beat |
| Da Silva et al. 2025 and Xu et al. 2026 citeturn7search0turn24view0 | Implicit activation manifold / utility manifold | Large-scale steering evaluation; preference–utility analysis | Many model families | Steering is brittle across models; utility often drops when interventions go off-manifold | Mandatory cautionary literature for product claims |

## Research Gaps, Metrics, and Hypotheses

The current literature strongly supports the existence of curved and structured concept manifolds, but it is still weak in three places: **observability**, **topology validation**, and **product-grade control**. We have evidence that manifolds matter; we do not yet have a mature theory of which observation interfaces recover them reliably, which distortion measures predict control quality, or how these findings generalize from toy benchmarks to domain models like genomic and epigenomic foundation models. citeturn14view1turn21view2turn36view0turn36view3

For your program, I recommend defining the following metrics as first-class objects:

- **Projection Shadow (PS).** For an observation map \(\pi\) from hidden state to an observable view—logits, restricted logits, a probe family, an SAE-group representation, or a low-rank layer projection—define PS as the structural fidelity of \(\pi(\mathcal M)\) to the latent manifold \(\mathcal M\). A practical version is a weighted combination of intrinsic-distance correlation, neighborhood preservation, and topology agreement. Low PS means the view is a poor shadow of the latent concept.
- **Structural Observability (SO).** Define SO as the recoverability of a concept’s **topology**, **metric**, and **causal controllability** from an observation interface. A useful decomposition is:  
  \[
  \text{SO} = \text{TopologyRecoverability} \times \text{MetricRecoverability} \times \text{ControlIdentifiability}.
  \]
  Topology recoverability can be barcode/Betti agreement; metric recoverability can be distance-matrix correlation; control identifiability can be the rank and conditioning of the local pullback Jacobian from intervention space to behavior space.
- **Local Geodesic Distortion (LGD).** For local neighborhoods, compare recovered geodesic distances to ground-truth conceptual distances or trusted manifold distances. This is the most direct “shadow distortion” measure and should be reported per layer, per task, and per observation type.
- **Off-Manifold Energy (OME).** Inspired by the cumulative output-energy/naturalness analysis in Wurgaft et al., define OME as the cumulative Bhattacharyya or Hellinger deviation of an intervention trajectory from the behavior manifold. This is the most product-relevant collateral-damage metric. citeturn14view0turn12view0turn11view10turn24view0

The highest-value research questions are the following:

1. **Layerwise observability hypothesis.** There exists a narrow depth band where SO peaks for a given concept family, and that band predicts where steering should be applied. Test by measuring PS, SO, and LGD across all residual-stream layers for the same benchmark concept. citeturn14view1turn21view2

2. **Shadow coupling hypothesis.** Observation channels with higher PS also yield lower OME under intervention. This is the core “observability predicts controllability” claim and should be a headline result if true. citeturn14view0turn24view0

3. **Topology difficulty hypothesis.** Circle and line geometries are easiest to observe; grids and cylinders are harder; trees and stratified density fields are harder still. Benchmark this directly using weekdays, letters, graph tracing, phylogeny, and fragmentomics. citeturn14view1turn17view1turn36view0turn36view3

4. **SAE dilution hypothesis.** As curvature, branching, or intrinsic dimensionality increase, single SAE features become worse shadows of the latent concept manifold, while grouped atoms or field-based views recover structure better. citeturn23view0turn17view0turn15view0

5. **Field-versus-vector hypothesis.** Linear field probes or manifold atlases will dominate single-vector probes on multi-dimensional or curved concepts in both readout fidelity and intervention precision. citeturn21view2turn32view2

6. **Geodesic steering hypothesis.** Geodesic steering will beat tangent steering, which will beat raw linear steering, in OME, off-target retention, and utility preservation for all nontrivial manifolds. citeturn14view0turn24view0

7. **Pullback recovery hypothesis.** If a desired behavior trajectory lies on the behavior manifold, optimization in activation space will recover a path close to the activation manifold; if it does not, recovery will require off-manifold excursions and utility will degrade. citeturn14view0turn11view10turn24view0

8. **Context-induced rewrite hypothesis.** Novel in-context semantics are recoverable as geometric rewrites only when the imposed geometry is weakly aligned with pretrained semantic correlations; otherwise pretrained structure remains a dominant shadow. citeturn17view1turn12view2

9. **Scientific-domain topology hypothesis.** Domain foundation models will often express **tree-like** or **stratified** manifolds rather than smooth Euclidean circles or sheets, so diffusion maps plus TDA plus graph geodesics should outperform PCA/UMAP-only workflows. citeturn36view0turn28view0turn1search6turn19search5

10. **Product hypothesis.** A geometry-aware observability layer can become a reusable product surface: model cards for concept geometry, shadow maps per layer/interface, and safe intervention schemas for high-value concepts. The strong caution is that this should be rolled out only for concept families where SO and OME have been benchmarked and are stable across seeds/models. citeturn7search0turn24view0

**Open questions / limitations**

- The newest manifold papers are very recent, and several do not yet expose mature public tooling on their landing pages. That means some reproducibility claims remain inferential rather than fully verified. citeturn11view0turn17view0turn23view0
- Most direct causal geometry evidence still comes from controlled tasks with known conceptual structure; full open-domain concept geometry remains much harder. citeturn14view1turn17view1turn21view2
- Tree and stratified manifolds are under-served by current interpretability tooling relative to circles and low-dimensional smooth curves. citeturn36view0turn28view0

## Benchmark Suite and Experimental Design

The benchmark suite should be deliberately mixed: some tasks with **known geometry**, some with **context-defined geometry**, and some with **scientific geometry** where the topology is approximately known but the embedding is unknown.

| Domain / task | Ground-truth geometry | Why it belongs | Difficulty | Expected signal |
|---|---|---|---|---|
| Weekdays / months reasoning citeturn12view1turn35view0 | Circle | Canonical cyclic concepts; strongest direct precedent | Low | High SO, low LGD, strong geodesic advantage |
| Letters / ages reasoning citeturn12view1 | Open interval / line | Sequential control case | Low | Strong metric recovery, weaker topology burden |
| In-context graph tracing: grid / cylinder citeturn17view1turn12view2 | Grid / cylinder | Tests context-induced geometry and multi-axis control | Medium | Field/atlas methods should beat single vectors |
| Gaussian belief-state inference citeturn21view2 | Smooth 2D sheet over mean and variance | Best controlled posterior-manifold task | Medium | Strong evidence for shadow observability and field-aware steering |
| Mountain Car world model citeturn14view2turn14view3 | 1D physical manifold with closed behavior curve | Cross-modality proof that geometry is not text-specific | Medium | Linear steering should blur / “teleport”; geodesic should stay coherent |
| Modular arithmetic / grokking toy transformers citeturn10search3turn35view0 | Circle / torus-like arithmetic structure | Mechanistic-growth benchmark for observability across training | Medium | SO should rise sharply near phase transition / grokking onset |
| Evo 2 phylogeny citeturn36view0turn36view1 | Tree / graph geodesic structure | Scientific domain with approximate ground truth | High | UMAP may look tree-like, but graph geodesics and TDA should matter more |
| Epigenomic Alzheimer’s fragmentomics pilot citeturn36view2turn36view3 | Density field / possibly stratified manifold | Product-relevant, hypothesis-generation domain | High | Observability may be partial; topology and density matter more than neat low-D curves |

The benchmark protocol should compare **three kinds of observation** and **four kinds of intervention**.

**Observation families**

- **Raw activations.** Residual stream, MLP activations, attention outputs, or encoder states.
- **Projected views.** Low-rank PCA subspaces, probe families, linear field probes, task-restricted logits, Hellinger-embedded behavior states.
- **Decomposed views.** SAE features, grouped SAE atom bundles, or manifold-atlas coordinates.

**Intervention families**

- **Linear chord steering.** Straight line between centroids in the chosen ambient representation.
- **Tangent steering.** Local linear steering in chart coordinates, reprojected after each step.
- **Geodesic steering.** Waypoints sampled along intrinsic manifold geodesics.
- **Behavior-pullback steering.** Specify a target path in behavior space, then optimize an activation path whose pushforward matches it. citeturn14view0turn21view2turn24view0

**Recommended manifold-estimation stack**

- **For known 1D tasks:** PCA to 16/32/64/128 dimensions, then natural cubic splines for open curves and periodic cubic splines for cyclic curves.
- **For known 2D tasks:** thin-plate splines or atlas charts with overlap; compare with diffusion maps.
- **For unknown but smooth manifolds:** local PCA + kNN graph geodesics + diffusion maps; use UMAP/PCA only for illustration.
- **For tree or branching domains:** kNN or mutual-kNN graph, shortest-path geodesics, Mapper graph summaries, persistent homology as a validator, not as the primary estimator. citeturn13view0turn13view1turn26view0turn1search6turn19search5turn28view0

**Hyperparameters to vary**

- Layer: every residual layer or at least quartiles plus the task-relevant band.
- Dimensionality reduction: 16, 32, 64, 128 retained components.
- Neighborhood graph \(k\): 5, 10, 20, 40 for synthetic tasks; for phylogeny include the published \(k=27\) as one tested point, not a fixed default.
- Geodesic discretization: 100, 150, 300 waypoints.
- UMAP: \(n\_neighbors \in \{15, 50, 200\}\), \(min\_dist \in \{0, 0.1, 0.5\}\) for figures only.
- TDA subsampling: 1k, 5k, 10k points or witness complexes where full Vietoris–Rips is too costly.
- Steering strength: matched endpoint-to-endpoint path length or matched target preference, never raw coefficient alone. citeturn36view0turn26view0turn24view0

**Validation criteria**

- **Metric recovery:** Pearson/Spearman correlation between recovered intrinsic distances and ground-truth conceptual distances.
- **Topology recovery:** barcode/Betti agreement, bottleneck or Wasserstein distance between persistent diagrams, or graph-structure recovery for trees/grids.
- **Control quality:** OME, behavior-manifold adherence, task utility retention, off-target KL/JS/Hellinger change, and per-step entropy profiles.
- **Inverse-problem quality:** local Jacobian rank and condition number for pullback control.
- **Seed robustness:** all results replicated across prompts, seeds, and at least three model families. citeturn14view1turn14view0turn24view0turn28view0

**Statistical tests**

Use bootstrap confidence intervals for all manifold metrics; paired permutation tests or paired t-tests for intervention comparisons on matched endpoints; Mantel or distance-correlation tests for distance-matrix alignment; and permutation-based significance tests for persistent-homology lifetimes. Correct across layers/tasks using Benjamini–Hochberg. These are methodological recommendations for the program, not claims from any one source.

This architecture diagram captures the workflow I recommend. It is a synthesis of the manifold/behavior coupling in Wurgaft et al., the belief-manifold framing in Sarfati et al., and the observation-bias perspective in the SAE papers. citeturn11view0turn21view2turn17view0turn23view0

```mermaid
flowchart LR
    A[Benchmarks with known or approximate geometry]
    B[Activation capture and behavior capture]
    C[Shadow views: logits / probes / SAE groups / low-rank projections]
    D[Manifold recovery and atlas construction]
    E[Topology and metric validation]
    F[Intervention operators: linear / tangent / geodesic / pullback]
    G[Behavior evaluation: utility / collateral damage / naturalness]
    H[Observability maps and product surfaces]

    A --> B
    B --> C
    B --> D
    C --> D
    D --> E
    D --> F
    E --> H
    F --> G
    G --> H
```

**Suggested figure pack**

- **Figure after Executive Summary:** concept schematic with latent manifold, observation shadows, and intervention paths.
- **Figure after benchmark table:** intrinsic-distance correlation plots for all tasks, with one panel per observation family.
- **Figure after manifold-estimation paragraph:** PCA/UMAP panels labeled explicitly as *illustration only*.
- **Figure after validation paragraph:** persistent homology barcodes / diagrams for circle, line, grid, tree, and fragmentomic domains.
- **Figure after intervention paragraph:** geodesic overlays versus linear chords in activation and behavior spaces.
- **Figure near product discussion:** layerwise shadow maps showing PS, SO, and LGD heatmaps across layers and observation types.

## Software Stack, Reproducibility, IP, and Budget

For the MVP, the right software stack is conservative and modular:

- **Instrumentation and activation editing:** urlTransformerLensturn8search0 for open autoregressive models, plus standard PyTorch / Hugging Face infrastructure.
- **SAE analysis:** urlSAELensturn8search1, supplemented by released weights from the Gemma Scope paper rather than immediate bespoke SAE training.
- **Topology:** urlripser.pyturn8search7 for persistence, and urlgiotto-tdaturn8search3 for pipeline-style topological ML components.
- **Differential geometry:** urlGeomstatsturn8search4 for geodesics, chart computations, and Riemannian primitives.
- **Optional steering toolkit:** urlactivation-steering toolkitturn18search15 as a convenience layer for baselines, not as the scientific core of the stack. citeturn11view19turn31view3turn29view0

The concrete code artifacts to produce are more important than the libraries themselves:

1. **A benchmark generator** for cyclical, sequential, graph, belief-state, and selected domain tasks.
2. **A versioned activation-cache schema** with layer, prompt, token-position, and concept labels.
3. **A manifold recovery module** supporting spline, graph-geodesic, diffusion-map, and atlas recoveries.
4. **A topology-validation module** computing persistent homology, Mapper summaries, and neighborhood-preservation metrics.
5. **An intervention API** implementing linear, tangent, geodesic, and pullback steering with matched budgets.
6. **A metrics package** for PS, SO, LGD, OME, and utility-retention.
7. **A figure notebook pack** that regenerates every paper/demo figure from cached intermediate files.
8. **A reproducibility manifest** that pins model checkpoints, tokenizers, prompt templates, random seeds, and data hashes. citeturn31view0turn31view3turn29view0

The right reproducibility posture is: **publish the evaluation framework and the low-risk benchmarks; protect the domain ontologies, intervention recipes, and high-value shadow maps**.

**Publish openly**
- Synthetic and semi-synthetic benchmarks.
- Metrics definitions and evaluation scripts.
- Small-model baselines on Pythia/Gemma/Llama-class open models.
- Figure-generation notebooks and reproducibility manifests.
- Negative results, including where shadows fail to recover topology or where steering is brittle. citeturn31view0turn31view3turn7search0

**Keep proprietary**
- Domain-specific concept atlases and shadow maps for your target verticals.
- Production steering policies and concept-control schemas.
- High-value grouped-feature libraries derived from private corpora or licensed models.
- Any clinically sensitive domain work, especially if tied to nonpublic data or operational deployment contexts. citeturn36view3

**Estimated MVP budget**

This is an estimate, not a sourced market quote.

- **Scope:** 3–4 model families, 6 benchmark tasks, 4 intervention methods, 1 domain pilot.
- **Team:** 1 research lead, 1 research engineer, 0.5 platform engineer, 0.25 domain scientist.
- **Compute:** roughly **600–1,500 A100/H100-equivalent GPU hours** if you rely mainly on open models and released SAEs rather than training new large SAE suites.
- **Storage:** roughly **3–8 TB** for prompt corpora, activation caches, derived manifolds, and figure artifacts.
- **Cash-equivalent cloud budget:** roughly **$8k–$30k**, depending on model mix, cache policy, and whether you recompute or store large activation slabs.

That estimate is intentionally lower than “train everything yourself” because Pythia gives checkpoint-rich open models, Gemma Scope provides released SAEs, and the large-scale SAE paper makes clear that comprehensive from-scratch SAE training can get expensive very quickly. citeturn31view0turn31view3turn29view0

**Estimated six-month budget**

Again, this is an estimate.

- **Scope:** 8–12 models, broader layer sweeps, checkpoint sweeps, 2–3 domain pilots, grouped-SAE or atlas-learning experiments.
- **Compute:** roughly **5,000–15,000 GPU hours**.
- **Storage:** roughly **20–80 TB** if you retain multi-layer activation caches and bootstrap outputs.
- **Cash-equivalent cloud budget:** roughly **$75k–$300k**.
- **Main cost driver:** not inference itself, but repeated activation caching, resampling, and if included, new large-scale SAE training or domain-model fine-tuning.

The key point is strategic: **do not let bespoke representation-learning infrastructure become the bottleneck before observability metrics prove their value.**

## Twelve-Week Program Plan

| Phase | Primary owner | Deliverables | Success criteria |
|---|---|---|---|
| Weeks 1–2 | Research lead + research engineer | Formal metric spec for PS, SO, LGD, OME; benchmark charter; data schema; model list | Metrics written tightly enough that two independent implementations would agree |
| Weeks 3–4 | Research engineer | Activation-cache pipeline on 3 open model families; weekdays/months/letters/ages and graph tasks running end-to-end | Reproducible centroids, distance matrices, and baseline figures across seeds |
| Weeks 5–6 | Research lead | Manifold recovery baselines: spline, graph geodesic, diffusion maps; topology validator; first synthesis memo | Correct topology and distance recovery on at least 4 known-geometry tasks |
| Weeks 7–8 | Research engineer + platform support | Linear, tangent, geodesic, and pullback steering operators; matched-budget evaluation harness | Geodesic or tangent steering significantly lowers OME versus linear on core tasks |
| Weeks 9–10 | Research lead + domain scientist | One scientific pilot: phylogeny or fragmentomics; layerwise shadow maps; grouped-SAE / field-probe comparison | Nontrivial domain structure recovered that survives seed/model checks |
| Weeks 11–12 | Research lead | Technical report, benchmark release package, product memo, demo storyboard, IP split memo | A clear go/no-go decision for turning the observability layer into a product component |

This timeline assumes that benchmark-first discipline is maintained. It follows the strongest lesson from the current literature: geometry claims are convincing only when paired with known structure, explicit metrics, and intervention tests. citeturn14view1turn17view1turn21view2turn7search0

```mermaid
gantt
    title Twelve-week neural geometry program
    dateFormat  YYYY-MM-DD
    axisFormat  %b %d

    section Foundations
    Metrics and benchmark spec           :a1, 2026-05-12, 14d
    Cache schema and model setup         :a2, 2026-05-12, 14d

    section Core experiments
    Activation extraction and centroids  :b1, 2026-05-26, 14d
    Manifold and topology baselines      :b2, 2026-06-09, 14d
    Steering operator implementation     :b3, 2026-06-23, 14d

    section Expansion
    Domain pilot and shadow maps         :c1, 2026-07-07, 14d
    Report, demo, and product memo       :c2, 2026-07-21, 14d
```

The most important “success” criterion for the end of the 12 weeks is not a paper draft or a pretty demo. It is whether you can show, on at least a few benchmarks, that **Projection Shadow and Structural Observability predict intervention quality better than conventional linear-feature heuristics**. If you can show that, you have not just joined the neural-geometry conversation—you have added a missing measurement layer that can plausibly become a research pillar and a product surface. citeturn14view0turn24view0turn23view0