# Structural Observability, Neural Geometry, and Neural Tomography Unification

This note defines the next research spine for this workspace. It treats the
current Perceptual Shadows suite as the first bridge experiment between
structural observability, neural geometry, neural tomography, mutual
observability fields, and KAN/MFKAN-style observer models.

## Research Boundary

Current evidence supports a synthetic navigational-diagnostic signal and one
narrow reverse-causal topology lead. It does not yet support geometry
replication, real-incident validity, model-understanding claims, steering
claims, or production-control claims.

KAN and MFKAN components should enter as candidate observer or reconstruction
models only after baseline observers, split discipline, calibration, and
negative controls are in place.

## Product Correction: DKM / Orion / KAN

The corrected product spine is not "inspect a surface and read detailed failure
modes." It is:

```text
typed observations -> DKM live field estimates -> Orion hindsight maps ->
forecast observers -> calibrated hypotheses and bounded action context
```

In this spine, a surface or manifold is an observer-frame artifact. It can
support forecasting, residual analysis, navigation, and candidate hypotheses.
It is not direct access to the system's true geometry.

KAN/MFKAN models belong in this product as forecast observers over typed fields,
historic maps, tomographic rows, and residual summaries. Their scientific claim
is added value over simpler baselines, not validation of the theory. The
executable validation program for this boundary is:

- `experiments/src/ps_suite/validation_program.py`
- `experiments/scripts/write_dkm_orion_kan_validation_program.py`
- `research/DKM_ORION_KAN_PRODUCT_VALIDATION.md`

## Shared Mathematical Object

Let the latent system state be a time-indexed structured object:

```text
z_t in Z
```

where `Z` may be a directed service graph with telemetry, a neural activation
geometry, a tomographic partial geography, an interferometric signal manifold,
or a hybrid graph-field object.

An observer frame is:

```text
F_i = (Pi_i, d_i, K_i, U_i, C_i)
```

where `Pi_i` is a measurement or projection operator, `d_i` is the metric or
divergence used in that frame, `K_i` is the local affinity or kernel, `U_i` is
uncertainty, and `C_i` is the claim class allowed by that frame.

An observation is:

```text
y_i(t) = Pi_i(z_t) + epsilon_i(t)
```

The mutual observability field between frames or sites is a calibrated relation:

```text
M_ij(t) = Phi(K_i, K_j, P_ij, R_ij, U_i, U_j, controls)
```

where `P_ij` measures preservation between frames, `R_ij` measures
task-relevant recovery or reachability, and controls measure what survives
under null, shuffled, destructive, or single-channel alternatives. A high
mutual-observability value is not a truth claim; it is a claim that one frame
preserves enough structure from another frame to support a named task under
declared controls.

The structural-observability graph used in the current suite is a first
instance:

```text
S(alpha) = alpha S_topo + (1 - alpha) S_tel
```

The next generalization is a typed, calibrated blend:

```text
S(w) = w_topo S_topo + w_tel S_tel + w_geom S_geom + w_tomo S_tomo + w_model S_model
```

with fixed-alpha baselines preserved so learned weights cannot hide failures.

## Reusable Local Assets

The current workspace contributes:

- `experiments/src/ps_suite/graphgen.py`: synthetic directed service graphs.
- `experiments/src/ps_suite/telemetry.py`: incident telemetry generation.
- `experiments/src/ps_suite/affinity.py`: topology and telemetry affinities,
  including undirected and reverse-causal topology modes.
- `experiments/src/ps_suite/operators.py`: backward diffusion and lead-lag
  scoring.
- `experiments/src/ps_suite/runner.py`: gated validation against null,
  single-channel, and causal-localization metrics.

Nearby Resonance Systems repos contribute reusable substrate:

- `neural-geometry/src/neural_geometry/sno_metrics.py`: structural neural
  observability metrics.
- `neural-geometry/src/neural_geometry/structure_recovery.py`: synthetic
  structure-recovery utilities.
- `neural-geometry/src/neural_geometry/cyclic_tomography_atlas.py` and related
  cyclic tomology modules: metadata-only atlas, profile, pattern, transition,
  and registry artifacts.
- `neural-geometry/src/neural_geometry/tomographic_feature_dataset.py`:
  tomographic feature dataset construction.
- `neural-geometry/src/neural_geometry/tomographic_feature_baseline_observer.py`
  and `tomographic_feature_mfkan_observer.py`: baseline and MFKAN-style
  observer surfaces.
- `neural-geometry/src/neural_geometry/tomographic_feature_split_contract.py`:
  split discipline for tomography experiments.
- `interferometric-systems/surrogate/structural_encoding.py`: delay,
  topological, wavelet, and phase-space structural encodings.
- `interferometric-systems/surrogate/dssm_surface.py`: DSSM-style surface
  construction.
- `interferometric-systems/surrogate/calibration_runtime.py`: uncertainty and
  calibration propagation.
- `interferometric-systems/surrogate/scaled_kan.py`: KAN training and validation
  workbench with fallback behavior.
- `Knowledge-Replicable-Geometry-Theory/experiments/`: prompt activation,
  cross-modal translation, and model-to-model transfer experiment lineage.

## Experiment Ladder

1. **Structural observability on directed systems.** Expand the current
   microservice generator across graph families, graph sizes, incident strata,
   missingness, topology direction, and calibrated blend weights.
2. **Synthetic hidden geometry.** Generate line, cycle, tree, grid,
   cycle-with-branches, stratified, and noisy-mixture latent geometries; mask
   most observations; evaluate reconstruction and mutual-observability fields.
3. **Neural tomography over local models.** Convert activation, behavior, and
   trace slices into partial geographies with observer-frame metadata,
   uncertainty, controls, and split contracts.
4. **Observer model comparison.** Compare simple baselines, graph/spectral
   methods, calibrated regressors, KAN, and MFKAN-style observers against the
   same hidden-geometry and tomography tasks.
5. **Interferometric transfer.** Reuse calibrated structural encodings and DSSM
   surfaces as a non-neural physical measurement domain, preserving the same
   claim ladder.
6. **Knowledge geometry transfer.** Use prompt-activation and model-transfer
   experiments only after observer-frame, split, and control contracts are
   stable.

## Immediate Implementation Wedges

1. Add a small `ExperimentManifest` schema for suite name, observer frames,
   gates, controls, metrics, artifact paths, and claim class.
2. Add a `PartialObservation` / `PartialGeography` adapter in this repo, with
   no raw activation payloads committed.
3. Add a synthetic hidden-geometry generator and reconstruction metrics beside
   `ps_suite`, starting with cycle-with-branches and tree fixtures.
4. Add an observer-model interface:

```text
fit(train_observations) -> observer_state
score(candidate_geometry, heldout_observations) -> calibrated_scores
```

5. Port or wrap baseline observers before MFKAN observers.
6. Produce a single cross-suite report that keeps these gates visible:
   null-control lift, single-channel lift, split validity, calibration,
   reachability, reconstruction distortion, topology preservation, and failed
   controls.

## Claim Discipline

- `geometry observed`: a measurable chart, graph, field, or partial geography
  exists.
- `geometry stable`: the measurement survives seeds, charts, splits,
  missingness, and controls.
- `geometry functional`: the structure improves a named task against null and
  single-channel baselines.
- `geometry replicated`: the effect transfers across systems, domains, or real
  incident data.

The current suite remains between `geometry observed` and a narrow candidate
`geometry functional` lead. The next program goal is not to add model
complexity first; it is to make the observer-frame contracts, gates, and
cross-domain experiment ladder strong enough that KAN/MFKAN and tomography
results can be interpreted without overclaiming.
