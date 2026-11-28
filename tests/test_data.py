"""Structure and integrity of the compiled dataset and codebook."""
import pandas as pd
import pytest

from sdg3_social_policy import data
from sdg3_social_policy.config import DATA_DIR, STRAT, OUTC


def test_shape_and_columns(d):
    assert d.shape == (48, 17)
    assert set(["POP_M", *STRAT, *OUTC]) == set(d.columns)
    assert d.index.is_unique
    assert "Djibouti" not in d.index


def test_codebook_matches_data(d):
    cb = pd.read_csv(DATA_DIR / "codebook.csv", keep_default_na=False)
    assert list(cb.code) == list(d.columns)
    for _, r in cb.iterrows():
        assert int(r.missing_countries) == int(d[r.code].isna().sum())


def test_missing_values_at_most_five_per_determinant(d):
    assert d[list(STRAT)].isna().sum().max() == 5


def test_validation_rejects_bad_values(d):
    bad = d.copy()
    bad.loc[bad.index[0], "SBA"] = 150
    with pytest.raises(ValueError):
        data.validate_data(bad)
    with pytest.raises(ValueError):
        data.validate_data(d.iloc[:-1])
