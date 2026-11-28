"""Shared fixtures: the dataset and one full analysis run per test session."""
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from sdg3_social_policy import analysis, data  # noqa: E402


@pytest.fixture(scope="session")
def d():
    return data.load_data()


@pytest.fixture(scope="session")
def results(d):
    return analysis.run_analysis(d)
