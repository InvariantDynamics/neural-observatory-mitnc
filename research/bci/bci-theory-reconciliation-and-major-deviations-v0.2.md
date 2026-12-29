# BCI Theory Reconciliation and Major Deviations

Date: 2026-08-06  
Compared artifacts: the earlier *From Neural Shadows to Trusted Control* position-paper draft and the Structural Neural Observability BCI research-program specification  
Disposition: reconciled into the integrated v0.2 paper/program

## Bottom line

The two versions were directionally aligned. The research program did not reject the earlier theory; it converted much of it into a stricter experimental contract. The largest gap was that the program preserved the scientific machinery while underexpressing the strategic reason the BCI work matters: epistemic provenance, transferable scrutiny, and a different basis for trust than model confidence or enterprise marketing.

Three tensions needed explicit repair:

1. OFS is central to the observer-frame and provenance architecture, while only the groupoid proposal is a sidecar.
2. Scientific BCI validation can strengthen trust in a bounded method, but public offline benchmarks are not critical-domain deployment evidence.
3. The first product wedge is a read-only observability instrument, while better decoding, active acquisition, prospective use, and control remain downstream hypotheses.

## Major-deviation matrix

| Theme | Earlier position paper | Research-program v0.1 | Severity | Reconciled v0.2 decision |
|---|---|---|---|---|
| Purpose and genre | A theoretical position paper explaining neural shadows, OFS, trust, and systems intelligence | A preregistration-oriented research specification | Complementary, not contradictory | One integrated artifact now has an abstract and strategic thesis while retaining executable hypotheses, controls, splits, and gates |
| OFS placement | OFS is the formalism connecting frames, transformations, epistemic boundaries, and provenance | The heading “OFS sidecar” could imply that OFS itself was peripheral | Major wording deviation | OFS is restored as the central frame-and-transformation architecture; graph-backed groupoid laws remain a bounded semantic sidecar |
| Trust thesis | BCI creates epistemic provenance and a stronger answer to “why trust this system?” | The commercial section focused mainly on a BCI diagnostic product | Major omission | Added the full chain: science tests method; BCI stress-tests it; open replication transfers scrutiny; enterprise benchmarks test domain performance; production establishes value |
| Critical-domain claim | At points, successful BCI work was described as validation or deployment where incorrect inference matters | Public NLB/FALCON work was correctly bounded as offline E3 evidence | Major claim-risk deviation | Offline benchmarks support scientific provenance, not critical deployment. Prospective, closed-loop, clinical, mechanistic, and operational claims remain separately labeled and separately authorized |
| Decoder and intervention ambition | Proposed invariants might improve robustness, active observation, navigation, and eventually control | The primary wedge stopped at diagnosing the observation-to-decoding boundary | Material sequencing difference | Kept the passive instrument first; added H7 for invariant-conditioned adaptation after H1–H5; preserved “navigation before intervention” and no current control authority |
| General kernel transfer | Suggested the adapters change while the kernel should remain the same across BCI, SRE, FinOps, security, and industrial systems | Prohibited promotion of BCI candidate metrics into the domain-independent kernel before cross-domain validation | Major architectural claim boundary | Canonical frame and provenance semantics should remain stable; particular metrics and algorithms are not presumed universal. Cross-domain transfer is a separate empirical ladder |
| Invariant language | Centered generator, action, orbit, invariant, and structural equivalence under meaningful transformations | Focused on existing SNO score vectors and BCI-domain primitives | Important conceptual omission | Added transformation-relative invariance with declared equivalence, tolerance, validity domain, and failure behavior |
| Neural tomography | Treated multiple projections and active observation as a coherent tomography program | Included active acquisition but did not fully define passive multi-frame tomography | Moderate omission | Added passive neural tomography first, blind sets and observational equivalence, then active acquisition under cost and risk |
| Metric vocabulary | Mentioned a broad mix of existing and proposed diagnostics, including Projection Shadow and Off-Manifold Energy | Bound the first program to the implemented `PSE_v1`, `PS_v1`, `SO_v1`, `LGD_v1`, and `LGDisc_v1` contracts | Deliberate maturity correction | Retain broad concepts as hypotheses, but claim-bearing work starts from implemented versioned metrics; no unimplemented diagnostic is treated as validated |
| Open science and moat | Proposed published, reproducible, open, and commercially deployed evidence while protecting selected assets | Required replication but did not specify what should be open versus protected | Strategic omission | Open definitions, protocols, synthetic generators, controls, failures, and a reference surface; protect customer data, operational adapters, control plane, accumulated deployment evidence, and safety-sensitive integration |
| Dataset program | Described experiment classes generically | Added current NLB, FALCON, MOABB, DANDI/NWB, licensing, and holdout constraints | Advancement, not deviation | Retain the specific staged dataset program and its current-source limitations |
| Groupoids | Raised local transformations and groupoids as an exploratory mathematical trail | Returned a qualified graph + groupoid laws + sheaf-overlap result | Aligned | Prototype against a total group action and unconstrained graph; defer Lie groupoids, stacks, and neural-mechanism claims |

## What is now settled

- **Structural Observability** is the canonical theory and schema spine.
- **Structural Neural Observability** is the BCI research specialization.
- **OFS** is the architectural system for observer frames, transformations, equivalence, provenance, and justified-claim boundaries.
- **Neural tomography** is the multi-frame inference program; active tomography is its later acquisition-policy branch.
- **Neural Atlas** remains a read-only aggregate evidence surface.
- **Groupoid laws** are a candidate local-transition semantic inside OFS, not the system's identity or the BCI critical path.
- BCI can establish bounded method evidence and scientific provenance. It cannot pre-validate enterprise outcomes.

## Residual tensions that should remain

These are productive tensions, not drafting defects.

### Instrument versus decoder

The near-term wedge diagnoses observability and calibration conditions. The scientific theory also asks whether invariants can improve adaptation. Both should be tested, but a diagnostic result must not be marketed as decoder improvement, and a better decoder must not be treated as proof of the geometry.

### General substrate versus domain specificity

The company thesis wants stable cross-domain primitives. The scientific program must still permit the possibility that some BCI metrics are neural-domain-specific. The kernel earns generality only where definitions, algorithms, and effects survive preregistered transfer tests.

### Trust thesis versus earned claims

The category statement remains powerful:

> **Don't trust the model. Trust the method by which the model knows about your system.**

It should be treated as a design obligation, not a present-tense proof. The method earns trust locally through explicit assumptions, evidence, controls, replication, provenance, abstention, and characterized failure—not through the BCI label alone.

## Reconciled evidence statement

The strongest defensible statement before experiments remains:

> We are building a falsifiable method for determining what structure a declared observer can recover from a partially observed dynamical system, how that conclusion changes under transformations of the observer, and where justified inference ends.

After successful controlled BCI benchmarks and independent replication, a stronger statement may become available:

> Bounded components of the method recovered reproducible, task-relevant structure and characterized failure under declared neural observer frames, baselines, perturbations, and held-out conditions.

Only independent enterprise experiments could then support:

> The same canonical constructs add decision or operational value in this declared technological domain.

This separation preserves the formidable commercial story without asking neuroscience to prove more than it can.
