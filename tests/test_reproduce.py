"""End-to-end reproduction: every number quoted in the manuscript is regenerated from the data."""
import pytest

from sdg3_social_policy.manuscript import EXPECTED, check_against_manuscript


@pytest.fixture(scope="module")
def check(results):
    return check_against_manuscript(results).set_index("key")


@pytest.mark.parametrize("key", list(EXPECTED))
def test_manuscript_number(check, key):
    r = check.loc[key]
    assert r.match, f"{r.description}: manuscript {r.manuscript}, reproduced {r.reproduced}"


def test_fsqca_has_unique_minimal_model(results):
    assert results["fsqca"]["LOWU5"]["solutions"]["complex"]["n_tied_models"] == 1


def test_run_is_deterministic(d, results):
    from sdg3_social_policy import analysis
    again = analysis.run_analysis(d)
    assert results["gradients"][["rel_gap", "lo", "hi"]].equals(again["gradients"][["rel_gap", "lo", "hi"]])
