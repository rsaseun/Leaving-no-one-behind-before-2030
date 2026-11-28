"""Load and validate the compiled country dataset (48 World Bank Sub-Saharan African economies)."""
import pandas as pd

from .config import DATA_DIR, STRAT, OUTC

N_COUNTRIES = 48
REQUIRED = ["POP_M", *STRAT, *OUTC]

# Plausible ranges (inclusive) used only to catch corrupted or mis-scaled files.
RANGES = {
    "POP_M": (0, 500), "POV": (0, 100), "FSCH": (0, 20), "CHILDMAR": (0, 100), "FIES": (0, 100),
    "EXCL_EPR": (0, 100), "MMR": (0, 2000), "SBA": (0, 100), "U5MR": (0, 300), "NMR": (0, 100),
    "HIV": (0, 50), "TB": (0, 2000), "FP": (0, 100), "ABR": (0, 300), "SCI": (0, 100),
    "FINHARD": (0, 100), "DTP3": (0, 100),
}


def validate_data(d):
    """Check the structure and value ranges of the dataset; raise ValueError on any problem."""
    problems = []
    if len(d) != N_COUNTRIES:
        problems.append(f"expected {N_COUNTRIES} countries, found {len(d)}")
    if d.index.duplicated().any():
        problems.append(f"duplicated countries: {list(d.index[d.index.duplicated()])}")
    missing_cols = [c for c in REQUIRED if c not in d.columns]
    if missing_cols:
        problems.append(f"missing columns: {missing_cols}")
    for c, (lo, hi) in RANGES.items():
        if c in d.columns:
            bad = d[c].dropna()
            bad = bad[(bad < lo) | (bad > hi)]
            if len(bad):
                problems.append(f"{c} outside [{lo}, {hi}] for {list(bad.index)}")
    if "POP_M" in d.columns and d["POP_M"].isna().any():
        problems.append("population (POP_M) must be complete")
    if problems:
        raise ValueError("Data validation failed: " + "; ".join(problems))
    return True


def load_data(data_dir=DATA_DIR, validate=True):
    """Return the country-level DataFrame indexed by country name."""
    d = pd.read_csv(data_dir / "sdg3_ssa_country_data.csv", index_col="country", float_precision="round_trip")
    if validate:
        validate_data(d)
    return d
