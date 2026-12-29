# Neural Observatory Repository Boundary

## Target state

Neural Observatory is the BCI domain program that turns the general observer
and structural-observability machinery into falsifiable neural experiments and,
only if those experiments justify it, useful BCI software.

```text
Neural Geometry research
          +
Structural Observability ──> OFS contracts
          +                       │
          └───────────────────────┤
                                  v
                         Neural Observatory
                    observations -> tests -> BCI function
```

## What this repository owns

- Neural observation and dataset contracts.
- Modality- and session-specific observer-frame instantiation.
- Synthetic oracle suites and neural benchmark adapters.
- Channel loss, noise, drift, missingness, and session perturbations.
- Decoder and measurement baselines.
- Preregistration, controls, split isolation, statistical evaluation, and
  falsification records.
- BCI-facing reports about recoverability, redundancy, drift, and calibration
  burden, when supported by evidence.

## What this repository consumes

- OFS record and provenance semantics.
- Structural Observability definitions and metrics.
- Neural Geometry and tomography hypotheses.
- Public benchmark APIs and approved dataset manifests.

Consumed components do not transfer their claim strength. A mathematically
defined metric is not biologically or functionally validated merely because it
can be computed on neural data.

## What this repository does not own

- The domain-independent OFS kernel.
- Enterprise products or their performance claims.
- Clinical diagnosis, treatment, medical-device claims, or patient care.
- Human-subject approvals, institutional sponsorship, or collaborator authority.
- A general claim that the human brain is fully reconstructable or observable.

## Evidence-transfer law

BCI evidence may validate a named method under the tested neural observer,
dataset, perturbation, split, baseline, and outcome contract. It does not
automatically validate another domain, decoder, modality, population, or
intervention. Transfer requires a new contract and new evidence.
