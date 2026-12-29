# Neural Observatory Documentation Index

## Program authority

1. [Integrated BCI theory and research program v0.2](../research/bci/from-neural-shadows-to-trusted-control-bci-theory-and-research-program-v0.2.md)
2. [BCI reconciliation and major deviations v0.2](../research/bci/bci-theory-reconciliation-and-major-deviations-v0.2.md)
3. [B0.1 observer-surface protocol contract](plans/b0-1-observer-surface-protocol-contract.md)
4. [B0.2 development-only synthetic oracle](plans/next-slice.md)
5. [B0.3 formal metric provider adapter](plans/b0-3-metric-provider-adapter-contract.md)
6. [B0.4 BCI-owned distinguishability collapse](plans/b0-4-distinguishability-collapse-contract.md)
   freezes the development-only metric, applicability boundary, and abstentions.
7. [B0.5 development measurement baselines](plans/b0-5-development-measurement-baselines.md)
8. [B0.6 development pilot preregistration](plans/b0-6-development-pilot-preregistration.md)
9. [B0.7 single-artifact harness conformance](plans/b0-7-development-harness-conformance.md)
10. [B0.8 training-block provider bridge conformance](plans/b0-8-development-provider-bridge-conformance.md)
11. [B0.9 single-artifact measurement bundle conformance](plans/b0-9-development-measurement-bundle-conformance.md)
12. [B0.10 single-seed degradation matrix conformance](plans/b0-10-development-degradation-matrix-conformance.md)
13. [B0.11 two-seed fold-manifest conformance](plans/b0-11-development-seed-fold-conformance.md)
14. [B0.12 invented-fixture numeric-operator conformance](plans/b0-12-development-numeric-operator-conformance.md)
15. [B0.13 complete development-pilot execution plan](plans/b0-13-development-pilot-execution-plan.md)
16. [B0.14 fold-local permutation-control amendment](plans/b0-14-development-permutation-control-amendment.md)
17. [B0.15 aggregate result-package conformance](plans/b0-15-development-result-package-conformance.md)
18. [B0.16 multi-seed matrix-runner conformance](plans/b0-16-development-multi-seed-runner-conformance.md)
19. [B0.17 read-only runtime preflight conformance](plans/b0-17-development-runtime-preflight-conformance.md)
20. [B0.18 prospective activation receipt conformance](plans/b0-18-development-activation-receipt-conformance.md)
21. [B0.19 run-bound preflight lifecycle conformance](plans/b0-19-development-run-bound-preflight-conformance.md)
22. [B0.20 authenticated activation-decision persistence conformance](plans/b0-20-development-authenticated-activation-decision-conformance.md)
23. [B0.21 activation-transaction coordinator conformance](plans/b0-21-development-activation-transaction-conformance.md)
24. [B0.22 operational-authorization workflow design](plans/b0-22-development-operational-authorization-workflow-design.md)
25. [B0.22 / MC_Maze_Small ten-decision owner sign-off checklist](plans/b0-22-mc-maze-small-ten-decision-sign-off-checklist.md)
26. [B0 claim ledger](claims/b0-claim-ledger-v0.1.md)

These documents govern the current program. Earlier or inherited documents do
not override them without an explicit reconciliation.

## Repository and data boundaries

- [Repository boundary](architecture/repository-boundary.md) separates Neural
  Observatory ownership from OFS, Structural Observability, Neural Geometry,
  clinical work, and enterprise claims.
- [Data governance](data-governance.md) defines what may enter Git and what must
  remain in controlled external storage.
- [Research corpus guide](../research/README.md) explains the authority classes.
- [Corpus boundary](../research/provenance/corpus-boundary.md) records included,
  deduplicated, and intentionally excluded material.
- `../research/provenance/source-lock.json` freezes the imported snapshots.
- [Protocol registry](../protocols/README.md) indexes the frozen B0.1 through
  B0.22 records and schemas.

## Evidence rule

A document, schema, validator, or passing repository test is not a neural or BCI
result. Claim-bearing work begins only under a frozen experiment contract with
declared data, observer frames, splits, baselines, controls, decision rules, and
failure behavior.
