# Data Governance Boundary

The bootstrap contains research text and source metadata only. It contains no
neural dataset, human-subject record, protected health information, model
weight, credential, or generated experiment payload.

## Allowed in Git

- Dataset citations, identifiers, checksums, licenses, and access instructions.
- Synthetic generators and small, non-identifying deterministic fixtures.
- Preregistration, split manifests, schemas, aggregate results, and bounded
  reports when their redistribution terms permit it.

## Not allowed in Git

- Raw or derived human neural data unless an explicit data-management plan and
  redistribution authority say otherwise.
- Participant identifiers, clinical records, PHI, consent documents, access
  credentials, private tokens, or institution-restricted exports.
- Model weights, large activations, generated run directories, or caches.
- A public dataset copy merely because the source can be downloaded.

Dataset onboarding must record provenance, license, consent/use restrictions,
modality, subject/session structure, preprocessing, intended claims, leakage
risks, and an outside-Git storage location before analysis begins.
