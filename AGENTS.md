# Neural Observatory Agent Guide

## Goal

Develop a reproducible BCI research and software program for structural
observability under partial neural observation.

## Repository boundary

This repository owns BCI hypotheses, preregistrations, dataset adapters,
observer perturbations, baselines, controls, evaluation packages, and bounded
BCI-facing software. It consumes but does not own the Observer Frame System,
the general Structural Observability kernel, or the broader Neural Geometry
program.

## Operating rules

- Preserve the distinction among hypothesis, protocol, implementation, result,
  interpretation, and validated claim.
- Never present a source snapshot as a BCI result.
- Never claim medical, clinical, biological, safety, or closed-loop control
  validity without direct evidence and the applicable approvals.
- Never infer enterprise, defense, finance, SRE, FinOps, or DevOps performance
  from a BCI result.
- Treat observer frames, embeddings, and visualizations as conditioned views,
  not ground truth.
- Require strong baselines, negative controls, leakage checks, subject/session
  separation, and explicit abstention or failure behavior.
- Keep raw neural data, human-subject data, PHI, credentials, weights, and run
  payloads outside Git. Commit only approved metadata and deterministic
  manifests.
- Imported files covered by `research/provenance/source-lock.json` are frozen.
  Update them by a new provenance-tracked import, not silent editing.
- Do not execute held-out or one-shot evaluations without explicit task-level
  authorization and a frozen preregistration.

## Required contract for substantial work

State the goal, boundary, non-goals, assumptions, evidence class, dataset and
split policy, baselines, controls, validation path, risks, and stop condition.

## Validation

Run:

```bash
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

Before reporting completion, also inspect `git diff --check`, `git status`, and
the configured remote. Do not commit or push unless explicitly requested.
