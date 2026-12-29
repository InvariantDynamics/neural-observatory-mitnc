# Contributing to Neural Observatory

This repository is distributed under the **MIT + No Capture License (`MITNC-1.1`)** (`SPDX-License-Identifier: LicenseRef-MITNC-1.1`). It is source-available, not OSI open source.

By submitting a pull request or patch you confirm you hold the rights to contribute under `MITNC-1.1`, add no secrets, personal health data, or private material, and are not acting for an Excluded Party as defined in Section 2 of `LICENSE`.

## Local Validation

```sh
python3 scripts/validate_repository.py
python3 -m unittest discover -s tests -q
```

## Evidence Discipline

- Preserve explicit claim ceilings and `NO_AUTHORITY` / `VIEW_ONLY` boundaries.
- Never delete or rewrite recorded negative results.
- Do not add real BCI/health data, raw signals, or model weights.

## License

See [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
