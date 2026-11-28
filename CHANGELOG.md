# Changelog

## 1.1.0 (2026-11-28)

Aligned with the revised manuscript submitted to the Journal of Public Health Policy.

- Added `docs/METHODS.md`, which documents every analytical choice and the conceptual and empirical justification
  for the five social determinants, with the literature cited in the manuscript (references 25 to 31).
- Added `src/sdg3_social_policy/manuscript.py` and `scripts/verify_manuscript_numbers.py`: 40 numbers quoted in the
  manuscript are recomputed and checked on every run (`outputs/results/manuscript_check.csv`).
- Added a test suite (`tests/`): unit tests of the fractional rank, slope index of inequality, calibration,
  Quine-McCluskey minimisation, necessity scores and required rates of reduction; dataset integrity tests; and
  end-to-end reproduction tests.
- Added data validation on load (`data.validate_data`), an expanded codebook (definitions, units, SDG indicator,
  direction, custodian agency, source URL and missing countries) and an Excel copy of the dataset.
- Factored the required rate of reduction into `required_arr` and `pace_class`; results are unchanged.
- Added `pyproject.toml`, `environment.yml`, `Makefile`, a GitHub Actions workflow, `.zenodo.json` and full author
  metadata in `CITATION.cff`. Removed unused dependencies (scikit-learn, statsmodels) from `requirements.txt`.
- Rewrote the documentation in formal, impersonal style consistent with the manuscript.

## 1.0.0 (2026-11-14)

- First release accompanying the original submission.
