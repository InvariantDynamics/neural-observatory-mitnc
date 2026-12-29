# B0.15 Development Result-Package Conformance

**Status:** Frozen aggregate schema and invented-fixture writer conformance;
pilot gate closed

**Evidence class:** `E1_RESULT_SCHEMA_AND_ATOMIC_WRITER_CONFORMANCE_ONLY`

**Execution authority:**
`INVENTED_RESULT_PACKAGE_SCHEMA_AND_EXTERNAL_WRITER_CONFORMANCE_ONLY`

**Scientific claim authority:** `NONE`

## Goal

Freeze the shape and publication mechanics of the future aggregate development
result before any complete-pilot runner exists. B0.15 resolves the B0.13
`result_package_schema_and_writer_not_implemented` blocker with a closed schema,
semantic validator, deterministic full-cardinality invented fixture, and an
external atomic no-clobber writer.

The slice answers:

> Can a result package preserve complete lineage, partial failures,
> counterevidence, fold-level outcomes, control outcomes, and the active claim
> ceiling without exposing raw or model payloads—and can that package be
> published atomically without overwriting prior evidence?

It does not answer whether the pilot can run or whether any structural metric
predicts decoder loss.

## Boundary and non-goals

B0.15 binds the exact B0.13 execution plan, B0.14 permutation-control
amendment, and result-package schema. It may build and externally write only
one named deterministic invented fixture.

It does not:

- generate a development surface or read a B0.10 feature or outcome;
- invoke the formal-metric provider or either decoder;
- fit M0, M1, or the association-break M1 from development records;
- compute a development fold loss or estimand;
- authorize writing or retaining a `DEVELOPMENT_PILOT_RUN` package;
- create an output root, overwrite an existing destination, or write in Git;
- consume any split or open the complete-pilot runner;
- select a threshold or compute a significance claim; or
- support B1, neuroscience, BCI-function, clinical, OFS, or cross-domain claims.

Schema validation and write authority are separate. The validator can assess
the structural shape of a future `DEVELOPMENT_PILOT_RUN`; the B0.15 writer
still refuses that run class.

## Frozen package shape

The closed result schema preserves the B0.13 topology and the B0.14 amendment:

| Section | Frozen cardinality or rule |
|---|---|
| Seed generation and matrix statuses | 12 ordered development seeds |
| Aggregate-row summary | 528 nominal rows with status, missingness, lineage, and content digests |
| Fold manifests | 72 ordered metric/decoder/held-out-seed entries |
| Association-break manifests | 72 B0.14 fold-local entries; the six historical global mappings are not executable controls |
| Fold results | 72 entries preserving M0, M1, association-break M1, available differences, statuses, and reasons |
| Estimands | Six metric/decoder entries with independent primary and control completion states |
| Failures | Preserved explicitly; incomplete folds cannot disappear |
| Counterevidence | Every nonpositive primary difference and every control that matches or exceeds primary must be listed |

Numeric values must be finite. A model loss is numeric exactly when its status
is `COMPLETE`; an abstained or failed model retains a null loss and a reason.
An estimand is computed only when all 12 required seed-level differences are
complete. Partial primary evidence may coexist with a complete control
estimand, but the incomplete primary estimand remains null.

Raw observations, latent states, target samples, predictions, model
parameters, and formal provider reports are forbidden. The claim ceiling
remains `scientific_claim_ready=false`, with no development significance,
threshold, BCI, clinical, OFS, or cross-domain support.

## Invented conformance fixture

The fixture exercises the entire schema without reading development values. It
contains 12 invented seed receipts, the 528-row summary, 72 fold manifests, 72
association-break manifests, 72 invented fold-result records, and six derived
invented estimand records.

One primary M1 fold is deliberately marked `ABSTAINED`, causing its primary
estimand to retain 11 complete seeds and a null macro-mean. One separate fold
has a nonpositive invented primary difference. The failure and counterevidence
ledgers must preserve both. These values test validation behavior only and are
not synthetic scientific evidence.

## Atomic writer contract

The caller must supply an existing, non-symlink directory outside the
repository. The writer:

1. revalidates the exact contract and package;
2. proves the package equals the deterministic named fixture;
3. writes compact sorted UTF-8 JSON plus a trailing newline to a mode `0600`
   temporary file in the destination directory;
4. flushes and `fsync`s that file;
5. publishes by an atomic same-directory hard link that fails if the final
   name already exists;
6. removes the temporary name and `fsync`s the directory; and
7. verifies the published bytes, byte count, and SHA-256 digest.

The writer never creates the output root, never overwrites a destination, and
never retries automatically. Tests verify that a second write leaves the first
artifact byte-identical and that temporary files are removed on success or
failure.

## Activation effect

B0.15 resolves one B0.13 blocker:
`result_package_schema_and_writer_not_implemented`.

After B0.14 and B0.15, four blockers remain:

- `multi_seed_runner_not_implemented`;
- `runtime_capacity_not_preflighted`;
- `execution_authorization_not_granted`; and
- `result_retention_not_authorized`.

The last item refers to actual development-pilot results. B0.15 authorizes
external retention only for its unmistakably invented conformance fixture.

## Validation and falsifiers

Run:

```shell
python3 -m unittest tests.test_development_result_package -v
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -v
```

B0.15 fails closed if an upstream binding or schema changes; cardinality or
ordering drifts; duplicate fold keys appear; loss/status or difference
arithmetic is inconsistent; an incomplete fold lacks a failure; required
counterevidence disappears; a numeric value is nonfinite; a raw/model payload
or stronger claim appears; an output path is missing, symlinked, or inside the
repository; a destination exists; or the writer receives anything other than
the exact invented fixture.

## Stop condition and next gate

Stop when both schemas, the contract, semantic validation, full-cardinality
fixture, atomic external write, no-clobber behavior, adversarial controls, and
repository validation pass. Do not run a development fold or retain an actual
pilot result under B0.15.

The realized closed successor is B0.16 multi-seed runner conformance. It uses
invented full-roster summaries and the existing B0.10 seed-1101 sentinel only;
it does not authorize the complete pilot. Runtime, provider, capacity, and
output-root preflight remains a separate later gate.
