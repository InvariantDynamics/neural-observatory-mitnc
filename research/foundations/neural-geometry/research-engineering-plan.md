# Research Engineering Plan

## Goal

Convert SNO from a formal scaffold into a reproducible research program that can test whether observer-frame distortion predicts explanation and steering failures.

## Boundary

This plan covers research code, fixtures, metrics, experiment reports, and manuscript-supporting artifacts. It does not cover production product code or deployed steering.

## Non-goals

- Do not claim Goodfire, Anthropic, or other external results as reproduced here.
- Do not claim universal manifold structure across all learned systems.
- Do not make clinical, biological, safety, or production-control claims.
- Do not optimize for demo visuals before intrinsic checks and baselines exist.

## Assumptions

- Synthetic fixtures should precede model activation experiments.
- Cluster-aware manifests should precede confirmatory statistical tests.
- GPT-2-scale local extraction should precede larger local or cloud model runs.
- Open-weight model access will be used for the first benchmark.
- Research outputs should be reproducible from manifests and command sets.
- Failure cases are useful research outputs, not defects to hide.

## Evidence class

This plan is a **planned research-engineering artifact**. It specifies work packages and acceptance gates; it does not assert benchmark results exist.

> SME update note — Post-run cyclic tomology diagnostics are now implemented as research-workbench infrastructure: abstraction decomposition, tomography atlas, layer profile, pattern catalog, transition matrix, and OSTR. They should be cited as diagnostic metadata artifacts that preserve frame compatibility, residuals, ambiguity, and novelty candidates. They are not R5 acceptance-gate evidence by themselves. The next planned research-engineering step is an OSTR-derived signature/fidelity dataset, followed by baseline surrogate observers before any MFKAN surrogate observer.

> ML/AI SME expansion note — Add a future work package before neural surrogate modeling: `R5a: Signature/fidelity dataset and baseline observer`. Acceptance gates should include row-level provenance, schema validation, split-leakage tests, shuffled-label controls, randomized-feature controls, baseline AUROC/AUPRC or RMSE/MAE as appropriate, Brier score / calibration error for risk outputs, and a documented abstention policy for frames outside training support.

> Research SME citation-chain note — The R5a expansion should include an audited bibliography before implementation: calibration and selective prediction for confidence/abstention, open-set recognition or novelty-detection literature for OSTR-style unknown/novel candidates, leakage-resistant evaluation literature for grouped splits, and surrogate-modeling literature only after baseline observers exist. Do not cite MFKAN as an authority surface unless the exact architecture paper, assumptions, and comparison baselines are verified.

## Research work packages

### R1: Synthetic geometry fixtures

Purpose: validate metric code before using model activations.

Fixtures:

- circle with known geodesic distances;
- interval with known order;
- tree with known graph distances;
- branched / stratified toy surface;
- density hole / off-manifold void fixture.

Acceptance gates:

- Projection Shadow Error is near zero for faithful projections;
- Projection Shadow Error rises under intentionally destructive projections;
- topology checks recover expected `beta_0` and `beta_1` on simple fixtures;
- all fixtures are deterministic under fixed seeds.

### R2: Frame registry parser

Purpose: make frame declarations executable.

Acceptance gates:

- rejects missing frame fields;
- validates metric/projection/intervention enum values;
- fingerprints stable frame IDs;
- writes round-trip JSON.

### R3: Metric engine v0

Purpose: compute minimum SNO metric set.

Metrics:

- Projection Shadow Error and Projection Shadow score;
- Structural Observability components;
- local neighborhood stability;
- topology summary;
- LGD and LGDisc summaries;
- activation-behavior geodesic correlation.

Acceptance gates:

- unit tests against synthetic fixtures;
- bootstrap confidence intervals where feasible;
- numerical stability under duplicate and sparse points;
- explicit failure when distances are undefined.

### R4: Model activation capture v0

Purpose: collect first model-internal specimens.

Requirements:

- local environment and dependency contract declared;
- GPT-2 small selected as the first local smoke-test target unless a documented blocker appears;
- activation capture layer declared;
- prompt templates versioned;
- cluster manifest emitted with concept, exemplar, template, seed, split role, model, and frame;
- target token/class set declared;
- storage path and checksum written.

Acceptance gates:

- activation manifest emitted;
- behavior manifest emitted;
- cluster manifest emitted and linked by every saved activation or behavior artifact;
- sample count and tensor shape validated;
- no secrets or private prompts included.

### R5: Cyclic benchmark v0

Purpose: first flagship result.

Concept families:

- weekdays;
- months;
- letters as a negative control for cyclic topology and geodesic advantage;
- modular arithmetic if tokenization permits stable prompts.

Acceptance gates:

- faithful frame identifies loop-like structure;
- destructive projection increases Projection Shadow Error and decreases Projection Shadow score;
- behavior manifold aligns with activation manifold above baseline;
- linear path and geometry-aware path compared;
- limitations stated.

### R6: Expanded benchmark suite

Purpose: test whether SNO generalizes beyond circles.

Domains:

- sequential: letters, ages, ordered severity;
- graph/tree: toy taxonomy, dependency graph;
- physical dynamics: mountain-car-like synthetic trace;
- operational toy: queue saturation or dependency blast radius.

Acceptance gates:

- each domain declares expected geometry;
- each domain includes at least one naive baseline;
- failure modes are reported, not hidden.

## Research outputs

- `report.json` for machine consumption;
- `report.md` for human review;
- figure bundle with frame metadata;
- benchmark result table;
- limitations and threat-to-validity section;
- manuscript-ready method notes.

## Manuscript path

Working title:

**Structural Neural Observability: Projection, Manifold Fidelity, and Geodesic Control in Learned Representations**

Paper sections mapped to engineering outputs:

| Paper section | Required artifact |
| --- | --- |
| From vectors to geometry | evidence map, synthetic fixture demos |
| Observer frames | frame manifests |
| Projection Shadow Error / Projection Shadow score | metric engine and benchmark results |
| Decision strings as paths | path reports |
| Experiments | benchmark suite |
| Limitations | failure-mode catalog |

## Validation path

Initial command contract after Python setup:

```sh
uv run pytest
uv run ruff check .
```

Research result validation:

- deterministic rerun from manifest;
- independent regeneration of metric reports;
- bootstrap or perturbation sensitivity check;
- reviewer checklist against `docs/evidence-map.md`.

## Risks and controls

- **Prompt leakage:** templates encode geometry too directly. Control: held-out templates and adversarial prompts.
- **Tokenization artifacts:** target tokens bias geometry. Control: inspect tokenization and compare alternate labels.
- **Metric mismatch:** chosen distance dominates conclusion. Control: report metric sensitivity.
- **Small concept set:** seven weekdays can overfit. Control: add months and modular arithmetic before broad claims.

Rollback is a Git revert for documentation-only sections. Research-code rollback must preserve validation reports for any cited result.
