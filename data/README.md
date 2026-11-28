# Data

| File | Content |
|---|---|
| `sdg3_ssa_country_data.csv` | Analysis dataset: one row per country (48 World Bank Sub-Saharan African economies), 17 variables. UTF-8, comma-separated, missing values left empty. |
| `sdg3_ssa_country_data.xlsx` | The same data (sheet `data`) with the codebook (sheet `codebook`), for users who prefer a spreadsheet. |
| `codebook.csv` | One row per variable: code, label, definition, unit, SDG indicator, direction, role in the analysis, custodian agency or source, source URL, field name in the source workbook, number of countries observed and missing, names of countries with missing values, and observed range. |

## Variables

- **Population weight:** `POP_M` (millions).
- **Social determinants (stratifiers and fsQCA conditions):** `POV`, `FSCH`, `CHILDMAR`, `FIES`, `EXCL_EPR`.
- **SDG 3 indicators:** `MMR` (3.1.1), `SBA` (3.1.2), `U5MR` (3.2.1, fsQCA outcome), `NMR` (3.2.2), `HIV` (3.3.1),
  `TB` (3.3.2), `FP` (3.7.1), `ABR` (3.7.2), `SCI` (3.8.1, fsQCA outcome), `FINHARD` (3.8.2), `DTP3` (3.b.1).

## Provenance

All values are the most recent country estimates published by United Nations custodian agencies and other
international sources (World Health Organization, UNICEF, UNAIDS, UNDESA, UNFPA, UNDP, the World Bank, the Food
and Agriculture Organization and the Ethnic Power Relations project at ETH Zurich) when the dataset was compiled.
`codebook.csv` names the source of each variable. Values are used as published, after unit harmonisation; no
values are imputed. Missing values occur only for determinants and family planning:

| Variable | Countries without a value |
|---|---|
| POV | Eritrea |
| FSCH | Somalia |
| CHILDMAR | Botswana, Cabo Verde, Equatorial Guinea, Mauritius, Seychelles |
| FIES | Equatorial Guinea, Eritrea, Gabon, Somalia |
| FP | Seychelles |

`data.load_data()` validates the file on every load (48 unique countries, all required columns, plausible
value ranges and complete population data) and stops with an explanatory error if a check fails.

## Reuse

The compiled dataset is released with the code under the terms in `LICENSE`. The underlying estimates remain the
work of their producers: reuse should cite the original sources listed in `codebook.csv` and respect their terms
of use. The Ethnic Power Relations dataset should be cited as Vogt et al. (2015), *Journal of Conflict
Resolution* 59:1327–42.
