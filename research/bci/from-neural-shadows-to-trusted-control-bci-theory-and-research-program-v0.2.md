# From Neural Shadows to Trusted Control

## Structural Observability, Observer Frames, and Brain-Computer Interfaces as a Scientific Testbed for Systems Intelligence

### Integrated theory, experimental program, and trust thesis — v0.2

Date: 2026-08-06  
Status: theoretical position and research-program specification; no experiment execution authorized  
Evidence class: E0 theory and design grounded in implemented E1 software contracts and external primary sources

## Abstract

Brain-computer interfaces confront an observability problem before they confront a decoding problem. The nervous system is never observed directly or completely: every electrode, sensor, time window, preprocessing pipeline, embedding, and decoder participates in constructing a restricted observer frame over a larger dynamical system. What the BCI receives is therefore not the neural system itself, but an observer-conditioned projection of it.

This paper develops a falsifiable framework for **Structural Neural Observability (SNO)** under partial observation. The framework asks which task-relevant distinctions survive a declared measurement surface, which apparent structures are induced by representation, which relational properties remain equivalent across admissible transformations, when observation loss places a ceiling on decoding, and whether selecting additional observations can reduce calibration burden. Neural geometry supplies candidate relational structure; neural tomography studies families of partial projections; and the Observer Frame System (OFS) represents the frames, transformations, provenance, and limits connecting measurement to justified inference.

BCI is proposed as a demanding scientific proving ground for this method family, not as automatic evidence for a general systems theory. Successful controlled BCI results could establish that bounded components recover useful and reproducible structure in a noisy, high-dimensional, nonstationary, partially observed dynamical system. They would not establish SRE, FinOps, security, defense, clinical, or closed-loop performance. Those claims require their own domain evidence.

The strategic consequence is **epistemic provenance**: a path toward systems that expose not merely a prediction and confidence score, but which observations supported a conclusion, which distinctions the observer preserved or destroyed, which transformations leave the conclusion stable, which alternatives remain consistent with the evidence, and where justified inference ends. The governing proposition is:

> **Do not trust the model merely because it can reason. Trust must be earned through the method by which the model knows about the system.**

## Executive decision

BCI should become the first biological proving ground for Structural Neural Observability, but it should remain an application of the wider Resonance system rather than redefine the company or the core theory.

The scientific question is:

> Given a task, a neural population, and a physically constrained observation surface, can observer-frame structural metrics predict which task-relevant distinctions survive measurement, when decoder performance will degrade, and which additional observations or calibration samples are worth acquiring?

The initial commercial question is narrower:

> Can a read-only observability instrument help BCI teams diagnose channel redundancy, recording drift, decoder feasibility, and recalibration need before they spend effort changing the decoder?

This is not a proposal to build an implant, a clinical device, or another general-purpose neural decoder. It is a proposal to instrument the measurement-to-decoding boundary.

The program should use the current repository term **Structural Neural Observability (SNO)** and add a BCI domain module under it. The earlier conversational label “Neural Structural Observability” should not create a second ontology or acronym.

## Strategic thesis and evidence transfer

The paper and the research program now share one evidence chain:

1. **Science tests the method.** Theory, controls, ablations, negative results, and peer review establish what a bounded construct can and cannot support.
2. **BCI stress-tests it.** Neural data exposes the machinery to partial observation, drift, heterogeneous sensors, latent state, subject variation, and difficult ground-truth conditions.
3. **Open science makes scrutiny transferable.** Reproducible protocols and an inspectable reference surface let independent researchers attempt falsification.
4. **Enterprise benchmarks test transfer.** SRE, FinOps, security, industrial, finance, and defense performance remain separate empirical claims under their own observer frames and baselines.
5. **Production establishes economic and operational value.** Customer outcomes, safety, certification, and mission assurance cannot be inherited from a neuroscience result.

This means that a public NLB or FALCON result can create scientific provenance without proving that the system has operated safely in a critical domain. Independent replication can strengthen trust in the bounded method. A prospective governed BCI study can strengthen external validity. Only separately authorized closed-loop, clinical, or real operational use could support stronger deployment claims.

Every BCI experiment should therefore return two explicitly separated result classes:

- a **neuroscience result** about neural representations, decoding, drift, calibration, or observation;
- a **substrate result** about the reliability boundary of a declared observer-frame construct.

Neither inherits the other's claims. A failed substrate hypothesis can coexist with a useful neuroscience result, and a useful BCI instrument does not validate an enterprise adapter.

The category thesis remains:

> **Don't trust the model. Trust the method by which the model knows about your system.**

This is a design obligation, not a present-tense validation claim. The method earns bounded trust through explicit assumptions, controls, replication, provenance, abstention, and characterized failure.

OFS is the architectural frame-and-transformation layer joining these questions. Structural Observability remains the canonical theory and schema spine; SNO is the BCI research specialization; OFS represents frames, local transformations, equivalence, provenance, and boundaries; Neural Atlas exposes validated aggregate evidence. The groupoid proposal is only one candidate semantic inside OFS, not OFS itself and not a replacement for graph storage.

The publication boundary should be selective rather than reflexively closed or fully open. Definitions, claim ledgers, experiment contracts, synthetic generators, frozen benchmark protocols, failure cases, and a reference implementation should be open enough for independent falsification. Customer data, operational adapters, enterprise control-plane behavior, accumulated deployment evidence, and safety-sensitive integration can remain protected.

## 1. Goal, boundary, and non-goals

### Goal

Build a falsifiable theory and benchmark program that tests whether declared observer-frame measurements predict downstream BCI decoding reliability across:

1. synthetic neural systems with known latent dynamics;
2. within-session public neural-population recordings;
3. multi-session intracortical BCI recordings with nonstationarity;
4. later, noninvasive EEG benchmarks as a modality-transfer test.

### Boundary

The present program ends at offline analysis, open-loop prediction, read-only evidence, and simulation-only acquisition planning until a separate safety and experimental authorization exists. The governing sequence is **navigation before intervention**: mapping observability, trajectories, boundaries, and failure regions does not by itself authorize control.

The following must remain distinct:

- measurement adequacy versus decoder adequacy;
- a full recorded population versus the biological latent system;
- metric software semantics versus metric scientific validity;
- open-loop prediction versus closed-loop BCI control;
- technical benchmark relevance versus commercial demand;
- scientific stress testing versus critical-domain deployment;
- method evidence versus enterprise domain performance;
- public BCI data versus Neuralink proprietary data;
- a valid artifact versus a passing scientific gate.

### Non-goals

- No claim that current BCIs read abstract knowledge, beliefs, or unconstrained thought.
- No medical, clinical, safety, regulatory, or therapeutic claim.
- No production steering, stimulation, robotic control, or patient-facing use.
- No claim that a smooth manifold exists when a graph, stratified space, switching system, or other latent geometry is the better object.
- No replacement of established decoder benchmarks with a proprietary score.
- No promotion of candidate BCI metrics into the domain-independent kernel before cross-domain validation.
- No direct Neuralink dependency. Neuralink's open-source `datarepo` is software, not a release of Neuralink neural data.

### Assumptions

- Task-relevant neural activity often has lower-dimensional or otherwise structured population organization, but its geometry may be non-smooth, nonstationary, input-driven, or only locally identifiable.
- A decoder can fail because the observation surface is insufficient, because the decoder is inadequate, or both.
- The full recorded channel set is only a richer reference observer; it is not latent neural ground truth.
- Public recordings are adequate for E3 external-domain validation, not for clinical validation.
- The current SNO formal metrics remain candidate instruments until they pass the new domain gates.
- Each experiment can test a neuroscience hypothesis and a substrate-reliability hypothesis, but the results must be reported separately.

## 2. Current system state

The live Resonance stack already supplies much of the required scientific machinery:

- `neural-geometry` contains frozen observer-frame semantics and deterministic implementations of `PSE_v1`, `PS_v1`, `SO_v1`, `LGD_v1`, and `LGDisc_v1`.
- Those implementations explicitly classify themselves as software-semantics contracts, not scientific validation.
- The repository already supports disjoint calibration, held-out evaluation, split-role isolation, aggregate-only artifacts, one-shot authorization, failure preservation, destructive controls, abstention, and exact lineage validation.
- `systems-resonance` supplies the E0–E5 evidence ladder and requires the system boundary, task, observer frame, resource profile, disturbance family, thresholds, controls, and evidence ceiling before claim-bearing evaluation.
- Structural Observability remains the canonical theory and schema spine.
- Neural Atlas is already bounded as a local, metadata-only, read-only evidence cockpit with separate validity, gate, maturity, and authority states.

The missing scientific surface is specific and manageable:

1. a versioned NWB/DANDI/FALCON dataset manifest;
2. a BCI observer-frame extension;
3. channel-subset and session-drift generators;
4. BCI decoder baselines and target metrics;
5. a task-conditioned information layer that is not conflated with `SO_v1`;
6. a BCI-specific preregistration and evaluator.

The current `neural-geometry` declared dependencies do not include PyNWB, DANDI, FALCON, or NLB tooling. These should enter through an optional, isolated BCI adapter environment rather than broadening the core runtime prematurely.

## 3. The formal theory

### 3.1 System, observer, and decoder

Let the latent neural-system state evolve as

\[
z_{t+1}=f(z_t,u_t,\xi_t),
\]

where \(u_t\) contains task inputs, feedback, or interventions and \(\xi_t\) contains unmodeled disturbance.

An observer frame \(F\) produces measurements

\[
y_t^{(F)}=\pi_F(z_t)+\epsilon_t.
\]

A decoder uses a causal history to estimate a task variable \(b_t\):

\[
\widehat b_t=D\!\left(y_{\le t}^{(F)}\right).
\]

For BCI work, the observer frame must include at least:

\[
F=(q,s,r,m,E,p,\Delta t,H,T,\rho,d,\nu),
\]

where:

- \(q\): subject or organism;
- \(s\): session and time range;
- \(r\): anatomical region;
- \(m\): recording modality and acquisition system;
- \(E\): exact electrode/channel roster;
- \(p\): preprocessing, spike-thresholding, smoothing, and artifact policy;
- \(\Delta t\): bin width or sampling interval;
- \(H\): allowed causal history;
- \(T\): task and target definition;
- \(\rho\): projection or latent estimator;
- \(d\): intrinsic/reference and frame distance contracts;
- \(\nu\): normalization and sampling measure.

Changing any of these can change what is observable. Therefore no BCI geometry result is valid without a complete frame declaration.

### 3.2 The exact decodability statement

The strongest safe theorem-level claim comes from information theory, not from a new SNO metric.

If the declared task induces the Markov chain

\[
B - Z - Y_F - \widehat B,
\]

then the data-processing inequality gives

\[
I(B;\widehat B)\le I(B;Y_F)\le I(B;Z).
\]

No decoder can recover task information that the observation operator removed.

For a \(K\)-class task, Fano's inequality implies

\[
P_e \ge
\frac{H(B)-I(B;Y_F)-\ln 2}{\ln K},
\]

up to the usual nonnegative truncation. For continuous targets, rate-distortion theory supplies the analogous statement: the achievable distortion cannot beat the distortion permitted by the information in \(Y_F\).

This establishes the conceptual ceiling. It does **not** establish that `SO_v1`, `PS_v1`, or another geometric score equals mutual information or directly computes the ceiling.

### 3.3 Structural metrics as predictors of proximity to the ceiling

The existing SNO metrics provide a frame-relative structural profile:

\[
\mathcal O(F)=
[PSE,PS,SO,LGD,LGDisc,\text{coverage},\text{topology},\text{stability}].
\]

The central empirical claim to test is:

> After controlling for channel count, firing statistics, signal quality, and task support, the SNO structural profile predicts downstream decoder degradation across decoder families and recording conditions.

The profile should remain a vector. A single scalar would hide topology failures, missing coverage, frame instability, and directional discordance. `SO_v1` is especially unsuitable as the only response because its binary topology term intentionally saturates the product at zero.

### 3.4 Reference geometries and claim ceilings

Different experiments permit different reference claims.

| Reference | What it supports | What it does not support |
|---|---|---|
| Known synthetic latent state | Recovery relative to declared generative truth | Biological validity |
| Full recorded channel population | Preservation relative to a richer measurement surface | Latent neural truth |
| Behavior/intent target geometry | Task-distinction preservation | Intrinsic neural geometry |
| Learned latent model | Structure under that estimator and training split | Estimator-independent truth |
| Cross-session aligned reference | Stability after the declared alignment | Stable biological mechanism |

At least two independent reference constructions should be used in real data. Estimator disagreement is a result, not an inconvenience.

### 3.5 Transformation-relative invariance

An invariant is not merely a quantity that remains numerically constant. It is a property that remains structurally equivalent under a declared family of transformations that should preserve the phenomenon of interest.

For admissible transformation \(g\), a candidate invariant satisfies

\[
I(g\cdot z) \simeq I(z),
\]

where the equivalence relation, tolerance, validity domain, and failure condition are part of the contract. The useful dynamical vocabulary is:

\[
\text{Generator}\rightarrow\text{Action}\rightarrow\text{Orbit}\rightarrow\text{Invariant}.
\]

This does not imply a single global symmetry group. Channel loss, chart alignment, session transfer, and cross-modal mappings may be defined only locally or partially. OFS must therefore represent where a transformation is valid, reversible, composable, approximate, unsupported, or destructive. The groupoid proposal in Section 11 is a candidate law layer for those local reversible transitions, not evidence that neural dynamics form a Lie groupoid.

### 3.6 Neural tomography

Let a family of observer frames \(\mathbb F=\{F_1,\ldots,F_k\}\) produce distinct projections \(Y_i=\pi_{F_i}(Z)+\epsilon_i\). Neural tomography asks whether the family jointly constrains structural properties that no individual frame can recover.

Tomography does not promise full latent reconstruction. Two latent systems may remain observationally equivalent under every available frame. Those blind sets and unresolved equivalence classes are part of the result. Passive multi-frame comparison belongs before active acquisition; active tomography asks which additional observation should be acquired under a declared cost and risk budget.

### 3.7 Candidate BCI-domain primitives

These are hypotheses inside the BCI module. They are not kernel primitives.

#### Task Shadow Collision

For task distance \(d_T\) and frame distance \(d_F\), define a collision event when task-distinct samples become measurement-near:

\[
\operatorname{TSC}_F(\tau_T,\tau_F)=
\Pr\left[
d_T(b_i,b_j)>\tau_T
\land
d_F(y_i,y_j)\le\tau_F
\right].
\]

Thresholds must be fixed on calibration support. This is a task-conditioned projection-shadow diagnostic, not a universal information measure.

#### Marginal Observation Contribution

For channel \(e_k\in E\), compute the change in the full observability vector after removal:

\[
\Delta\mathcal O(e_k)=
\mathcal O(F_E)-\mathcal O(F_{E\setminus e_k}).
\]

The scientific question is whether this vector predicts held-out performance loss better than firing rate, tuning, decoder weight magnitude, mutual-information estimates, or random selection.

#### Frame Drift Residual

For sessions \(s_i,s_j\), align frames using training/calibration support only and measure residual structural distortion, topology disagreement, coverage change, and task-shadow change. The residual is a candidate early-warning signal for recalibration need.

#### Calibration Information Gain

For a candidate labeled trial, channel, or acquisition action \(a\), estimate the expected reduction in frame ambiguity or task-shadow collision per unit of user/lab burden. This belongs to active tomography and should be tested only after passive metrics are valid.

## 4. Falsifiable hypotheses

### H1 — Structural predictive validity

Across channel subsets and noise conditions, adding the frozen SNO vector to a basic measurement model improves held-out prediction of decoder loss.

Baseline model inputs:

- channel count;
- total and mean firing rate;
- simple variance and missingness summaries;
- signal-to-noise or threshold-crossing stability where available;
- task coverage.

Candidate model inputs add only preregistered SNO components. The primary estimand is held-out incremental predictive value, not correlation on the development masks.

### H2 — Decoder-class portability

The ordering of observer frames by structural adequacy remains useful across at least one linear and one nonlinear decoder. Failure would indicate that the metric is decoder-specific rather than an observation-surface instrument.

### H3 — Marginal channel value

Marginal structural contribution predicts the held-out damage caused by channel removal better than channel-count, firing-rate, decoder-weight, tuning-strength, and random-selection baselines.

### H4 — Early warning under drift

Changes in the observability vector precede or accompany decoder degradation under simulated channel loss, gain drift, noise, temporal misalignment, and real cross-session changes. The metric must beat direct drift baselines such as firing-rate shift, covariance shift, and decoder confidence.

### H5 — Cross-session recalibration burden

Residual structural disagreement between a held-in reference frame and a new-session frame predicts how much labeled calibration data is needed to recover a fixed performance target.

### H6 — Active observation value

A calibration policy that selects observations by expected structural ambiguity reduction reaches a frozen decoding target with fewer labels than random, uncertainty-only, and diversity-only acquisition.

### H7 — Invariant-conditioned adaptation

After the passive observability instrument passes H1–H5, a representation or adaptation policy conditioned on preregistered transformation-relative invariants improves cross-session decoding under an equal calibration, compute, and data budget relative to benchmark-native alignment and adaptation baselines.

H7 is deliberately downstream. Failure would show that the instrument may diagnose observation conditions without supplying a superior decoder. A positive result would remain an offline BCI result until separately authorized prospective and closed-loop testing.

### Falsification outcomes that must be preserved

- Channel count and simple firing statistics explain the results as well as SNO.
- Predictive signal exists only for one decoder.
- Results disappear under time-blocked or condition-disjoint splits.
- The metric works only when behavior labels leak into its construction.
- Full-channel-reference results do not transfer to synthetic ground truth.
- Structural drift follows decoder error but supplies no earlier or independent signal.
- A simpler covariance or alignment method dominates the proposed geometry.
- Invariant-conditioned adaptation does not outperform access-matched alignment or benchmark-native adaptation.
- Topology or local-geometry terms add variance but no predictive value.

Any of these would refine the theory and prevent premature product claims.

## 5. Data program

### 5.1 Owned synthetic oracle suite — first scientific gate

Create a small, fully controlled neural-population generator with:

- linear-Gaussian latent dynamics;
- a nonlinear cyclic or switching latent system;
- a reaching-like controlled dynamical system;
- Poisson or negative-binomial spiking observations;
- configurable channel mixing, dropout, noise, saturation, gain drift, lag, and sampling density;
- known latent state, task target, observation operator, and channel contribution.

This gives the program a license-safe oracle and lets the existing known-geometry controls be reused. The external [Computation-through-Dynamics Benchmark](https://www.biorxiv.org/content/10.1101/2025.02.07.637062v1) is a valuable comparison because it provides synthetic neural tasks and dynamics metrics, but its current [GitHub repository](https://github.com/snel-repo/ComputationThroughDynamicsToolkit) reports no license. Do not vendor or redistribute its code until that is resolved.

Evidence ceiling: E2 controlled synthetic result.

### 5.2 Neural Latents Benchmark — within-session external validation

The [Neural Latents Benchmark](https://neurallatents.github.io/) provides public neural spiking datasets and local evaluation tooling. The four core datasets supply deliberately different regimes:

- `MC_Maze`: delayed reaching with straight and curved trajectories in PMd/M1;
- `MC_RTT`: self-paced naturalistic sequential reaching in M1;
- `Area2_Bump`: input-driven somatosensory activity under mechanical perturbation;
- `DMFC_RSG`: cognitive timing with no simple moment-by-moment behavioral correlate.

The [official dataset descriptions](https://neurallatents.github.io/datasets) make this a useful heterogeneity ladder rather than four interchangeable motor datasets. The [NLB codepack](https://github.com/neurallatents/nlb_tools) includes loading, preprocessing, baseline, and local evaluation code.

Important 2026 boundary: NLB ended new EvalAI submissions and released the formerly private test evaluation data in January 2026. New work must therefore create hash-bound internal development, metric-training, calibration, primary, and replication roles. The original public test set is no longer an untouched confirmatory surface.

Recommended order:

1. `MC_Maze` for the first real-data observer-subset test;
2. `MC_RTT` for less trialized behavior;
3. `Area2_Bump` for external-input and perturbation sensitivity;
4. `DMFC_RSG` for a harder cognitive/time geometry.

Evidence ceiling: E3 external public-domain validation, with the explicit caveat that the new holdout is internally governed over public data.

### 5.3 FALCON — cross-session and BCI-relevant validation

[FALCON](https://snel-repo.github.io/falcon/) is the most direct benchmark for the commercial wedge. Its primary problem is stable intracortical decoding over weeks with minimal new-day calibration. The [NeurIPS benchmark paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/8c2e6bb15be1894b8fb4e0f9bcad1739-Paper-Datasets_and_Benchmarks_Track.pdf) documents five multi-session datasets:

- `M1`: monkey reach/grasp and EMG;
- `M2`: monkey finger movement;
- `H1`: human high-dimensional arm/hand intent;
- `H2`: human attempted handwriting;
- `B1`: songbird vocalization.

The [official package](https://github.com/snel-repo/falcon-challenge) provides held-in and small held-out calibration splits and DANDI links. Movement tasks use \(R^2\), handwriting uses word error rate, and birdsong uses spectrogram MSE. The datasets are NWB-formatted and released on DANDI under CC BY 4.0.

Recommended order:

1. `M2` or `M1` to establish multi-session movement mechanics;
2. `H1` for human BCI relevance;
3. `H2` only after the framework handles discrete sequence targets;
4. `B1` as a cross-species communication stress test, not a core investor claim.

FALCON is open-loop. Its paper explicitly warns that better open-loop predictions need not imply better closed-loop control because users adapt through feedback. No FALCON result may be presented as a closed-loop or clinical result.

Evidence ceiling: E3 external benchmark validation. Independent rerun by another team would be E4.

### 5.4 MOABB — later noninvasive modality transfer

[MOABB](https://moabb.neurotechx.com/docs/index.html) is a stronger first noninvasive benchmark surface than a broad OpenNeuro search because it standardizes datasets, paradigms, pipelines, and within-session, cross-session, and cross-subject evaluation. Use it only after the intracortical program has a stable metric contract.

Start with one multi-session motor-imagery dataset and frozen Riemannian, CSP/LDA, and compact neural baselines. Treat EEG as a different observation regime, not a lower-resolution version of the same subject's invasive recording.

Evidence ceiling: separate E3 modality transfer.

### 5.5 Neuralink `datarepo` — integration surface, not evidence

Neuralink's [official `datarepo` announcement](https://neuralink.com/updates/datarepo/) and [open-source repository](https://github.com/neuralinkcorp/datarepo) expose a declarative, read-only catalog layer over heterogeneous data sources. Neuralink explicitly states that this is not a release of Neuralink data.

The right future contribution is a public-data demonstration:

> Define a `datarepo` catalog over versioned NWB/DANDI assets and validated SNO aggregate artifacts, then expose read-only queries and Neural Atlas metadata views.

That becomes worthwhile only after the BCI metrics have domain evidence. It is not part of the first scientific gate.

## 6. Experiment design

### 6.1 Unit of analysis

The inferential unit is never an individual time bin.

Use:

- synthetic system instance and observation-operator seed;
- trial or contiguous temporal block;
- channel-mask family and mask seed;
- session;
- subject/dataset family for external generalization.

Bootstrap and uncertainty procedures must cluster at the highest unit that generated the dependence. Nested channel subsets and adjacent time bins cannot be treated as independent observations.

### 6.2 Observer degradations

Generate declared observer frames by varying:

- channel count and exact roster;
- random versus spatially structured channel removal;
- high-importance and low-importance channel removal;
- gain and offset drift;
- additive and count noise;
- channel saturation/clipping;
- temporal binning and lag;
- missing intervals;
- spike-threshold variation where raw voltage permits;
- cross-session change;
- latent projection dimension and estimator;
- task and condition coverage.

Every degraded frame must retain lineage to its richer reference frame.

### 6.3 Decoder baselines

Use simple baselines before complex models.

Minimum set:

1. constant/mean predictor;
2. linear ridge or Wiener filter with frozen lag window;
3. Kalman-style decoder for continuous movement tasks;
4. compact nonlinear temporal model such as GRU;
5. one benchmark-native reference model where reproducible.

NLB co-smoothing and behavior metrics should be preserved when applicable. FALCON's official task metrics remain the headline endpoints on FALCON. SNO metrics are explanatory covariates, not replacement leaderboard metrics.

### 6.4 Measurement baselines

Compare SNO against:

- channel count;
- total spike count and firing-rate moments;
- pairwise covariance drift;
- principal-angle or Procrustes alignment residual;
- decoder confidence or residual variance;
- channel tuning strength;
- decoder weight magnitude;
- leave-one-channel-out decoder loss;
- mutual-information estimators where their assumptions are satisfied;
- random channel ranking.

### 6.5 Controls

Required negative and destructive controls:

- behavior-label permutation within appropriate blocks;
- time permutation that preserves channel marginals while destroying dynamics;
- channel-identity permutation;
- randomized projection with matched dimension;
- synthetic preserving versus destructive observation operators;
- no-geometry model using only count and firing summaries;
- no-topology, no-stability, no-task-shadow, and no-temporal ablations;
- random channel masks matched on channel count;
- estimator disagreement and random-reference-distance controls;
- cross-condition or cross-session holdout.

Required invariance checks:

- channel reordering;
- frame renaming;
- admissible orthogonal coordinate changes where the metric contract should be invariant;
- rescaling only when the declared scale policy permits it.

### 6.6 Split policy

Use the existing role discipline:

1. `CONTRACT_ONLY` — schema and synthetic sentinels;
2. `DEVELOPMENT` — implementation and candidate inspection;
3. `METRIC_TRAINING` — estimator fitting only;
4. `CALIBRATION` — scale, thresholds, and selection rules;
5. `PRIMARY_EVALUATION` — one-shot claim-bearing result;
6. `REPLICATION` — separate seed, session, dataset, or subject; never pooled with primary.

Time-series splits must be temporally blocked. Cross-session claims require held-out sessions. Cross-subject claims require subject-disjoint splits. Repeated task conditions must not straddle roles in ways that leak trial templates or target trajectories.

### 6.7 Primary statistical test

For the first real-data gate, fit two preregistered meta-models on non-primary observer frames:

\[
M_0: L_D(F) \leftarrow
\text{channel count + firing summaries + task coverage},
\]

\[
M_1: L_D(F) \leftarrow
M_0 + \mathcal O(F).
\]

Here \(L_D(F)\) is held-out decoder loss or degradation for decoder \(D\). The primary estimand is the held-out incremental predictive value of \(M_1\) over \(M_0\), macro-aggregated across preregistered mask families and reported with cluster-aware uncertainty.

Do not select a universal numeric success threshold in this design document. Freeze it after the synthetic metric-training and calibration roles, before the real-data primary split is opened.

Secondary analyses:

- Spearman ordering of observer frames;
- calibration of predicted failure probability;
- decoder-class interaction;
- marginal-channel ranking precision;
- time-to-warning under drift;
- labels-to-target-performance in active calibration.

### 6.8 Interpretation matrix

| Geometry predicts decoder loss | Decoder improves | Interpretation |
|---|---|---|
| Yes | Yes | Observation instrument may identify recoverable frames and useful adaptation |
| Yes | No | Instrument detects measurement adequacy, but decoder remains inadequate |
| No | Yes | Decoder gains do not depend on the proposed structural signal |
| No | No | Neither instrument nor decoder addresses the tested failure |

This matrix prevents a good decoder from being treated as proof of the geometry and prevents a good geometry score from being treated as proof of useful decoding.

## 7. Staged validation trajectory

| Stage | Question | Data | Evidence ceiling | Promotion gate |
|---|---|---|---|---|
| B0 | Can the BCI observer frame, dataset manifest, split firewall, and report schema fail closed? | Metadata and synthetic sentinels only | E1 | Schema, lineage, mutation, and no-authority tests pass |
| B1 | Do metrics recover known observation damage and predict decoder loss? | Owned synthetic oracle | E2 | Candidate beats basic baselines and destructive controls across two system families |
| B2 | Does the signal survive public real neural data? | NLB `MC_Maze` primary; other NLB datasets replication/transfer | E3 | Incremental held-out prediction survives time, mask, and decoder controls |
| B3 | Does it predict session drift and calibration need? | FALCON M1/M2, then H1 | E3 | Drift residual predicts held-out performance and label burden beyond simple drift baselines |
| B4a | Does active selection reduce calibration burden? | FALCON calibration surfaces; simulation only | E3 | Frozen policy beats random/uncertainty/diversity acquisition without test leakage |
| B4b | Can declared invariants improve adaptation under equal resources? | FALCON held-out sessions; offline only | E3 | Frozen invariant-conditioned method beats access-matched alignment and benchmark-native adaptation |
| B5 | Does the construct transfer to noninvasive BCI? | MOABB multi-session motor imagery | E3 | Directionally consistent value under separate modality contract |
| B6 | Can another team reproduce the result? | Frozen public package | E4 | Independent environment and analysis reproduce the registered claim |
| B7 | Does a bounded claim survive prospective data? | Newly acquired data under a separate institutional protocol | E3 if internally run; E4 only after independent replication | Outcome and analysis are preregistered before acquisition; no retrospective benchmark substitution |

No listed stage authorizes clinical, closed-loop, or production control claims. E5 is reserved for a mechanistic account that survives targeted intervention and serious alternatives; it is not earned by publication, benchmark performance, or deployment rhetoric.

## 8. Mapping into the existing stack

### Structural Observability

Owns canonical frame, projection, restriction, blind-set, and mutual-observability semantics. The BCI program should reference these schemas rather than fork them.

### Observer Frame System

Owns the architectural representation of declared frames, transformations, validity domains, equivalence relations, provenance paths, blind sets, and justified-claim boundaries. OFS consumes the canonical Structural Observability semantics; it does not redefine them. Its first BCI role is typed evidence and transition bookkeeping, not online orchestration or control.

### Neural Geometry

Owns the BCI research adapter, observer-frame derivations, formal SNO metric execution, synthetic oracle, channel-mask generator, and aggregate report package. Raw NWB assets, spikes, distances, models, and bootstrap samples remain outside Git.

### Systems Resonance

Owns the preregistration, evidence-stage ceiling, split and authorization gates, result preservation, cost/resource ledger, and product-promotion boundary. A BCI experiment may reuse its contract pattern without implying that a BCI is “resonant.”

### TypedWorld

Later owns semantic types such as:

```text
NeuralSystem
RecordingSession
ElectrodeArray
Channel
ObservationSurface
SpikeTrain
BehaviorTarget
Decoder
CalibrationEpisode
ObserverFrame
Projection
DriftEvent
```

The first research slice should not require a cross-repo TypedWorld change.

### Horizon / Neural Atlas

Consumes validated aggregate read models only. Initial BCI views should show:

- exact frame and channel roster;
- metric components, not one score;
- decoder performance and baseline comparison;
- channel marginal-contribution map;
- session drift and calibration burden;
- pass, fail, abstain, blocked, and missing evidence;
- protocol, split, digest, and non-claims.
- provenance from observation through transformation to conclusion;
- observer-induced blind sets and surviving alternative explanations;
- sensitivity to channel, session, preprocessing, and reference-frame removal.

The UI remains read-only and performs no metric computation.

### External integration boundary

For local research, the adapter may read versioned offline NWB assets directly from the outside-Git lab. Before promotion, the workspace should decide whether NWB/DANDI and `datarepo` connectors belong behind an existing gateway or a dedicated scientific-data driver. Do not force a BCI source adapter into the model-provider gateway without a repo-level architecture review.

Any future cross-repo integration should remain schema-first, shared-object based, and NATS-first.

## 9. Product modules if the science works

These are conditional products, not implemented capabilities.

### Observation Surface Profiler

Compares channel rosters and preprocessing frames, identifies redundancy, and separates missing information from decoder weakness.

### Decoder Feasibility Report

Reports whether the current observation frame resembles previously recoverable or unrecoverable regimes, with uncertainty and abstention. It does not promise an absolute decoder ceiling.

### Drift Sentinel

Monitors changes in structural fidelity, coverage, topology, and task collisions across sessions and flags when recalibration is likely to be required.

### Calibration Budgeter

Estimates the amount and type of labeled calibration data needed to restore a target performance range.

### Channel Portfolio Optimizer

Ranks channels or channel groups by unique structural contribution under cost, power, bandwidth, and reliability constraints.

### Multimodal Evidence Catalog

Combines neural streams, device telemetry, behavior, imaging, and experimental lineage through read-only catalog and Atlas views. Neuralink `datarepo` is a plausible public integration target after metrics are validated.

### Epistemic Provenance / Trust Surface

Shows why an inference is justified under a declared frame: supporting observations, preserved and destroyed distinctions, transformation stability, sensitivity to observation removal, unresolved alternatives, and the exact boundary beyond which the system must abstain. This is more than model confidence, but it is not a universal trust score.

The strongest near-term buyer claim would be:

> We instrument the observation surface so BCI teams can tell whether a failure is caused by missing neural information, recording drift, redundant channels, or the decoder itself.

That claim still requires customer discovery and benchmark evidence.

## 10. Smallest defensible next slice

### B0 — BCI observer-surface preregistration, contract only

Implement no real-data measurement yet.

Deliverables:

1. `bci_observer_frame_v1` schema extending the canonical observer frame by reference;
2. `bci_dataset_manifest_v1` with DANDI ID, published version, asset path, digest, license, subject/session, channel roster, modality, task, and raw-payload policy;
3. `bci_observer_subset_protocol_v1` for one synthetic sentinel and NLB `MC_Maze` planning;
4. deterministic channel-mask and split manifests without reading reserved data;
5. frozen baseline, control, metric, effect-estimand, and failure taxonomy;
6. aggregate-only report schema compatible with Neural Atlas;
7. mutation tests for target leakage, channel-roster drift, split overlap, missing frame fields, unauthorized execution, and raw-payload inclusion;
8. a payload-free preflight command.

Stop condition:

> Stop before downloading or opening claim-bearing neural support. B1 synthetic execution and B2 NLB access each require their own explicit authorization after the B0 contracts pass review.

This slice creates the scientific control surface without consuming evidence or colliding with the current dirty `neural-geometry` worktree.

## 11. OFS integration: bounded groupoid sidecar

The groupoids investigation produced a qualified recommendation:

> Use graph storage with groupoid laws for reversible local frame transitions, and sheaf-style constraints for observation overlap and gluing. Do not make Lie groupoids or stacks part of the BCI critical path.

### Adopt into OFS vocabulary now

- `Frame` as an object;
- `PartialArrow` with source, target, and validity domain;
- identity, inverse, and partial composition for genuinely reversible transitions;
- orbit as reachability under the declared reversible arrows;
- isotropy as frame-local gauge freedom or observational symmetry;
- Čech overlap and cycle/cocycle consistency checks.

### Prototype later

- a small sheaf-compatible observation layer for noisy local-to-global consistency;
- regime-boundary candidates based on changes in valid domains, orbit type, isotropy, or map rank.

### Defer

- Lie groupoids and algebroids;
- stacks, Morita-equivalence infrastructure, bibundles, and higher categorical machinery;
- claims that mathematical strata are physical or neural regimes.

### Why this matters

A single global group action is too strong when a transition is valid only for some states or observer overlaps. A bare property graph is too weak unless it also enforces identity, inverse, composition, and validity-domain laws. The useful architecture is therefore:

\[
\text{graph storage}
+\text{groupoid laws for reversible local equivalence}
+\text{sheaf constraints for observation gluing}.
\]

The minimum falsifiable OFS prototype should compare a total group-action API, an unconstrained graph, and a graph-backed partial groupoid on bounded translations, overlapping charts with a seeded cocycle violation, and a finite local-symmetry patch. If the groupoid layer does not reduce invalid representable states or improve consistency detection, it should not be promoted.

Primary mathematical anchors: [Weinstein on groupoids and local symmetry](https://arxiv.org/pdf/math/9602220), [Meinrenken's groupoid notes](https://www.math.toronto.edu/mein/teaching/MAT1341_LieGroupoids/Groupoids.pdf), [Lawson and Lenz on pseudogroups and partial symmetries](https://arxiv.org/pdf/1107.5511), the [Stacks Project sheaf condition](https://stacks.math.columbia.edu/tag/00AK), and [Hansen and Ghrist on cellular sheaves and Laplacians](https://arxiv.org/abs/1808.01513).

The groupoid law layer is an OFS semantic sidecar. OFS itself is central to the paper's frame, transformation, and epistemic-provenance thesis. The groupoid layer does not alter the BCI experiment ladder unless its own prototype passes the declared comparison against a total group action and an unconstrained graph.

## 12. Risk register and rollback

| Risk | Control | Rollback |
|---|---|---|
| Geometry is an artifact of the estimator | Multiple references, destructive controls, estimator disagreement | Demote to estimator-specific diagnostic |
| Behavior leaks into the metric | Neural-only primary metric path; task-conditioned terms isolated as secondary | Remove task-conditioned term and rerun under a new protocol |
| Correlated masks inflate significance | Cluster by mask family, trial, session, and dataset | Recompute with highest-level clustering; preserve original failure |
| Public NLB test is overfit | New hash-bound splits; transparent “public data” limitation | Treat all NLB results as development and move confirmation to FALCON |
| FALCON open-loop result is overclaimed | Persistent open-loop limitation in every report | Block closed-loop language and product promotion |
| Complex metric adds no value | Channel-count, firing, covariance, alignment, and confidence baselines | Keep the simpler instrument |
| Topology saturates `SO_v1` | Report component vector and raw errors | Do not use scalar `SO_v1` as sole endpoint |
| Cross-modality comparison becomes invalid | Separate modality contracts and evidence packages | Remove pooled analysis |
| External benchmark license is unclear | Do not vendor unlicensed CtD code | Use owned synthetic oracle only |
| BCI evidence is rhetorically inherited by enterprise products | Separate method, transfer, application, and economic claim ledgers | Remove inherited claim and require domain benchmark |
| Public offline work is described as critical deployment | Label benchmark, prospective, closed-loop, clinical, and operational evidence separately | Retract the stronger language and return to the earned evidence stage |
| Neuroscience becomes a marketing stunt | Preserve independent collaborators, negative results, conventional baselines, and publication autonomy | Stop product promotion; report the scientific result on its own terms |
| BCI module forks core schemas | Reference canonical frame and metric contracts | Delete the duplicate schema and restore reference binding |
| Raw neural data enters Git | Outside-Git lab, manifest-only repository artifacts, safety scanner | Remove artifact, rotate any exposed credential, invalidate package |
| Product UI looks authoritative | Preserve frame, uncertainty, lineage, failure, and authority state | Fall back to tabular metadata-only report |

## 13. Success criteria

The program earns a stronger scientific claim only if:

1. the synthetic oracle shows expected monotonic and non-monotonic behavior under preserving and destructive projections;
2. SNO adds held-out predictive value beyond measurement-count and signal-statistic baselines;
3. the result transfers across at least two decoder classes;
4. the effect survives blocked temporal splits and independent mask families;
5. at least one NLB transfer dataset reproduces the direction;
6. FALCON cross-session results predict calibration burden beyond simple drift metrics;
7. failures, abstentions, and exceptions remain visible;
8. another environment can reproduce the frozen public package;
9. open artifacts expose enough of the method, protocol, controls, and failures for an independent falsification attempt.

Invariant-conditioned adaptation is a secondary success branch, not a prerequisite for the passive instrument claim. If it beats access-matched baselines, the paper may report an offline adaptation result. If it does not, the diagnostic program stands or falls on H1–H5 without pretending to be a better decoder.

The commercial wedge becomes credible only after technical evidence is paired with interviews showing that BCI teams will pay to reduce recalibration time, channel-selection effort, decoder-debug time, or device-telemetry investigation burden.

The wider systems-intelligence thesis requires a second, independent ladder: the same canonical constructs must be instantiated and tested in each enterprise domain without changing their semantics after outcomes are observed. BCI evidence may justify taking that transfer hypothesis seriously; it cannot pre-validate it.

## 14. Source map

- [Neural Latents Benchmark overview](https://neurallatents.github.io/)
- [NLB dataset descriptions](https://neurallatents.github.io/datasets)
- [NLB codepack and public 2026 evaluation data](https://github.com/neurallatents/nlb_tools)
- [NLB NeurIPS paper](https://arxiv.org/abs/2109.04463)
- [FALCON official benchmark](https://snel-repo.github.io/falcon/)
- [FALCON NeurIPS paper](https://proceedings.neurips.cc/paper_files/paper/2024/file/8c2e6bb15be1894b8fb4e0f9bcad1739-Paper-Datasets_and_Benchmarks_Track.pdf)
- [FALCON code and DANDI dataset links](https://github.com/snel-repo/falcon-challenge)
- [DANDI documentation](https://docs.dandiarchive.org/introduction/)
- [Neurodata Without Borders](https://nwb.org/)
- [MOABB](https://moabb.neurotechx.com/docs/index.html)
- [Computation-through-Dynamics Benchmark](https://www.biorxiv.org/content/10.1101/2025.02.07.637062v1)
- [Long-term stability of cortical population dynamics](https://www.nature.com/articles/s41593-019-0555-4)
- [BCI stabilization through low-dimensional alignment](https://pmc.ncbi.nlm.nih.gov/articles/PMC7822646/)
- [Robustness to future neural variability](https://pmc.ncbi.nlm.nih.gov/articles/PMC5159828/)
- [Neural constraints on learning](https://www.nature.com/articles/nature13665)
- [Neuralink `datarepo` announcement](https://neuralink.com/updates/datarepo/)
- [Neuralink `datarepo` source](https://github.com/neuralinkcorp/datarepo)

## Final program statement

A BCI is a coupled inference-and-control system operating through a severe observation bottleneck. The right first contribution from Resonance is not to promise a better decoder. It is to make that bottleneck measurable, its provenance inspectable, and its blind sets explicit.

The program succeeds if it can tell a BCI engineer, with calibrated evidence:

> These distinctions are still present in the observed neural population; these have collapsed under the current channel and session frame; this subset is redundant; this drift is likely to require recalibration; and this is where changing the decoder cannot recover information that was never observed.

If independent science eventually supports those statements, the commercial consequence is not that every Resonance application becomes trustworthy by inheritance. It is that the company can offer a scientifically scrutinized way of establishing what a model is entitled to know about a system—and then test that method again under the observer frames, baselines, risks, and outcomes of each enterprise domain.
