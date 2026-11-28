# sdg3-social-gradients-policy

**Leaving no one behind before 2030: social gradients, configurational pathways and policy priorities for the health Sustainable Development Goal in Sub-Saharan Africa**

Saheed A. Raji, Abolade Oladimeji, Michael Demehin and Emmanuel Wunude. Manuscript submitted to the *Journal of Public Health Policy*.

This repository contains the compiled dataset, the analysis code and the tests required to reproduce every number,
figure and table in the manuscript. A single command regenerates all outputs and checks 40 numbers quoted in the
text against a fresh run.

## Study in brief

The study ranks the 48 World Bank Sub-Saharan African economies by five social determinants (extreme poverty,
female schooling, child marriage, food insecurity and political exclusion) and measures gradients in 11 SDG 3
indicators. It applies three complementary methods:

1. **Cross-national social gradients.** Slope index of inequality (SII) on a fractional rank, expressed as a
   percentage of the mean, with 2,000 bootstrap resamples (seed 2030) and a population-weighted sensitivity analysis.
2. **Fuzzy-set qualitative comparative analysis (fsQCA).** Direct calibration, necessity tests (consistency ≥ 0.90),
   truth tables (consistency ≥ 0.80, PRI ≥ 0.65) and Quine–McCluskey minimisation, with conservative and
   parsimonious solutions for low under-five mortality and high service coverage and for their negations.
3. **Acceleration needed by 2030.** Annual rate of reduction required between 2023 and 2030 for maternal,
   under-five and neonatal mortality, compared with the recent observed pace and across social profiles.

Principal results reproduced by the code: 37 of 55 gradients are statistically significant; under-five mortality is
56% to 79% and maternal mortality 69% to 115% of the mean higher at the disadvantaged end; five configurations are
sufficient for low under-five mortality (solution consistency 0.89, coverage 0.58); and 45 countries need more than
double the recent pace to meet the maternal mortality target.

## Justification for the social determinants

The determinants were selected on conceptual and empirical grounds. The social determinants of health framework
identifies income, education, gender relations and political power as structural conditions that produce a graded
relationship between social position and health (Marmot 2005; Marmot et al. 2008). Each determinant has a documented
pathway to the health targets: income support reduces child and maternal mortality (Richterman et al. 2023); women's
education accounted for about half of the global decline in child mortality between 1970 and 2009 (Gakidou et al.
2010); child marriage is associated with adverse maternal and child health (Fan and Koski 2022); food insecurity
predicts infant mortality in the region (Beyene 2023); and ethnic political favouritism shapes schooling and survival
(Franck and Rainer 2012), measured here with the Ethnic Power Relations dataset (Vogt et al. 2015). Ranking countries
by each determinant follows the logic of the slope index of inequality (Mackenbach and Kunst 1997). Full details,
parameters and references are given in [`docs/METHODS.md`](docs/METHODS.md).

## Repository structure

```
sdg3-social-gradients-policy/
├── data/
│   ├── sdg3_ssa_country_data.csv    analysis dataset (48 countries x 17 variables)
│   ├── sdg3_ssa_country_data.xlsx   same data with the codebook, as a spreadsheet
│   ├── codebook.csv                 definitions, units, SDG codes, sources, URLs, missing countries
│   └── README.md                    provenance and reuse
├── docs/
│   ├── METHODS.md                   analytical choices, parameters, determinant justification, references
│   └── PUBLISHING.md                GitHub upload, anonymised review copy, Zenodo DOI
├── src/sdg3_social_policy/
│   ├── config.py                    paths, constants, calibration anchors, targets, plotting style
│   ├── data.py                      data loading and validation
│   ├── analysis.py                  all computations (run_analysis, save_results)
│   ├── manuscript.py                numbers quoted in the manuscript and the check against a fresh run
│   ├── figures.py                   one function per figure
│   ├── tables.py                    one function per table
│   └── docx_tables.py               editable Word tables (horizontal rules only)
├── scripts/
│   ├── _bootstrap.py                import path, output folders, results cache
│   ├── 00_run_analysis.py           analysis only
│   ├── make_all.py                  analysis, all figures and tables, manuscript check
│   ├── verify_manuscript_numbers.py manuscript check only
│   ├── figures/                     one script per figure
│   └── tables/                      one script per table
├── tests/                           unit, data-integrity and end-to-end reproduction tests (pytest)
├── reference_results/               numerical results and manuscript check from the release run
├── .github/workflows/reproduce.yml  continuous integration: tests and full reproduction
├── requirements.txt                 pinned dependencies (Python 3.13)
├── environment.yml                  conda alternative
├── pyproject.toml                   installable package and pytest settings
├── Makefile                         make all | test | verify | figures | tables | clean
├── CITATION.cff, .zenodo.json       citation and archiving metadata
├── CHANGELOG.md
└── LICENSE                          MIT
```

## Quick start

```bash
git clone https://github.com/<github-username>/sdg3-social-gradients-policy.git
cd sdg3-social-gradients-policy
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python scripts/make_all.py                             # about 30 seconds
python -m pytest -q                                    # 57 tests, about 20 seconds
```

`make_all.py` runs the analysis, writes the numerical results to `outputs/results/`, caches them in
`outputs/cache/results.pkl`, regenerates all figures (`outputs/figures/`, PNG and LZW-compressed TIFF at 600 dpi,
greyscale) and tables (`outputs/tables/`, CSV and editable Word, plus `All_Tables.docx`), and writes
`outputs/results/manuscript_check.csv`. Individual outputs can be rebuilt from the cache:

```bash
python scripts/00_run_analysis.py                     # analysis only
python scripts/figures/figure_01_social_gradients.py  # one figure
python scripts/tables/table_01_configurations.py      # one table
python scripts/make_all.py --use-cache                # all figures and tables from the cache
python scripts/verify_manuscript_numbers.py           # manuscript check (exit status 1 on any mismatch)
```

With `make`: `make install`, `make all`, `make test`, `make verify`, `make clean`.

## Figures

| Manuscript | Script | Function | Output | Content |
|---|---|---|---|---|
| Figure 1 | `scripts/figures/figure_01_social_gradients.py` | `figures.figure_1_social_gradients` | `outputs/figures/Figure_1.png/.tif` | Social gradients in 11 SDG 3 indicators (SII, % of mean) |
| Figure 2 | `scripts/figures/figure_02_fsqca_xy_plots.py` | `figures.figure_2_fsqca_xy` | `outputs/figures/Figure_2.png/.tif` | fsQCA solution membership against outcome membership |
| Figure 3 | `scripts/figures/figure_03_required_acceleration.py` | `figures.figure_3_required_acceleration` | `outputs/figures/Figure_3.png/.tif` | Required annual rate of reduction to 2030 by country |

## Tables

| Manuscript | Script | Function | Output | Content |
|---|---|---|---|---|
| Table 1 | `scripts/tables/table_01_configurations.py` | `tables.table_1_configurations` | `outputs/tables/Table_1.csv/.docx` | Configurations sufficient for low under-five mortality and high service coverage |
| Table 2 | `scripts/tables/table_02_policy_portfolio.py` | `tables.table_2_policy_portfolio` | `outputs/tables/Table_2.csv/.docx` | Social policy portfolio for the health targets before 2030 |
| Supporting A1 | `scripts/tables/table_A1_social_gradients.py` | `tables.table_a1_social_gradients` | `outputs/tables/Table_A1.csv/.docx` | All 55 gradients with bootstrap intervals (equal and population weights) |
| Supporting A2 | `scripts/tables/table_A2_necessity.py` | `tables.table_a2_necessity` | `outputs/tables/Table_A2.csv/.docx` | fsQCA necessity analysis |
| Supporting A3 | `scripts/tables/table_A3_truth_tables.py` | `tables.table_a3_truth_tables` | `outputs/tables/Table_A3.csv/.docx` | fsQCA truth tables |
| Supporting A4 | `scripts/tables/table_A4_policy_gap.py` | `tables.table_a4_policy_gap` | `outputs/tables/Table_A4.csv/.docx` | Required annual rate of reduction by country |

## Numerical results

| File (in `outputs/results/`) | Content |
|---|---|
| `gradients.csv` | 55 gradients: SII, % of mean, bootstrap interval, significance, predictions at both ends, population-weighted estimates |
| `fsqca_calibrated.csv` | Fuzzy-set memberships for 40 countries |
| `necessity_*.csv`, `truth_table_*.csv`, `fsqca.json` | Necessity tests, truth tables and all solutions (including negated outcomes) |
| `policy_gap.csv`, `policy_gap.json` | Required rates of reduction and pace classes by country; summaries by social profile |
| `headline.json` | Summary counts quoted in the Results section |
| `manuscript_check.csv` | Each quoted number, its reproduced value, the tolerance and the result |

`reference_results/` holds the same files from the release run, so that a new run can be compared file by file.

## Tests

`tests/test_methods.py` checks each method against inputs with known answers (fractional ranks, an exact linear
gradient, calibration anchors, Quine–McCluskey covers, necessity scores and required rates of reduction).
`tests/test_data.py` checks the dataset and codebook. `tests/test_reproduce.py` runs the full analysis, confirms
that it is deterministic and checks every number listed in `src/sdg3_social_policy/manuscript.py`.

## Reproducibility

- Random draws use one fixed seed (`SEED_BOOTSTRAP = 2030` in `config.py`); results are identical across runs on
  the pinned versions in `requirements.txt` (Python 3.13).
- No result depends on hash randomisation or wall-clock time. Label placement uses a fixed iteration budget
  (`ADJUST_ITER`), and the fsQCA minimisation enumerates every equally minimal model and keeps the one with the
  highest solution coverage (then consistency); the number of tied models is stored as `n_tied_models`.
- Figures use Arial or Liberation Sans when installed and the matplotlib default otherwise; only the font changes.
- The release was verified by running `make_all.py` and the test suite on a clean copy of the repository.

## Data availability

The dataset in `data/` was compiled from public estimates of United Nations custodian agencies and other
international sources; `data/codebook.csv` gives the source and URL of each variable. For double-blind review, an
anonymised copy of this repository can be shared through a service such as Anonymous GitHub
(anonymous.4open.science); after acceptance, the release can be archived on Zenodo using `.zenodo.json` to obtain
a DOI for the data availability statement.

## Related repositories

Three companion repositories use the same compiled dataset to address different questions with different methods:
`sdg3-data-science-policy` (conference paper 1), `sdg3-socioecological-dynamics` (conference paper 2) and
`sdg3-socioecological-coevolution` (SSHO Health & Well-being submission). This repository reports only the analyses in the *Journal of Public Health Policy* manuscript.

## Citation

Please cite the article and this repository (see `CITATION.cff`).

## Licence

Code and compiled dataset: MIT (see `LICENSE`). The underlying estimates remain the work of their producers;
please also cite the original sources listed in `data/codebook.csv`.

## Contact

Corresponding author: Saheed A. Raji (SARaji@co.pg.md.us), ORCID [0000-0002-5890-5414](https://orcid.org/0000-0002-5890-5414).
