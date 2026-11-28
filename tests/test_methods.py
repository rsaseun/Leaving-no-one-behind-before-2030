"""Unit tests of the methods on small inputs with known answers."""
import numpy as np
import pandas as pd

from sdg3_social_policy import analysis as A
from sdg3_social_policy.config import COND


def test_ridit_equal_weights():
    x = np.array([10.0, 30.0, 20.0, 40.0])
    r = A.ridit(x, np.ones(4), disadvantaged_high=True)
    # highest value = most disadvantaged = rank closest to 0
    assert np.allclose(np.sort(r), [0.125, 0.375, 0.625, 0.875])
    assert r[3] == 0.125 and r[0] == 0.875


def test_ridit_population_weights():
    r = A.ridit(np.array([1.0, 2.0]), np.array([3.0, 1.0]), disadvantaged_high=False)
    assert np.allclose(r, [0.375, 0.875])


def test_sii_exact_linear_gradient():
    # Outcome falls linearly with rank: 100 at the disadvantaged end, 50 at the advantaged end.
    x = np.arange(1, 11, dtype=float)  # higher = more disadvantaged
    r = A.ridit(x, np.ones(10), True)
    y = 100 - 50 * r
    gap, rel, p0, p1 = A.sii(y, x, np.ones(10), dis_high=True, adverse=True)
    assert np.isclose(p0, 100) and np.isclose(p1, 50)
    assert np.isclose(gap, 50)
    assert np.isclose(rel, 100 * 50 / y.mean())


def test_sii_sign_for_favourable_outcome():
    x = np.arange(1, 11, dtype=float)
    r = A.ridit(x, np.ones(10), True)
    y = 40 + 40 * r  # favourable outcome, better at the advantaged end
    gap, *_ = A.sii(y, x, np.ones(10), dis_high=True, adverse=False)
    assert gap > 0  # positive = disadvantaged end fares worse


def test_calibration_anchors():
    for v, full, cross, non in COND.values():
        m = A.calib([full, cross, non], full, cross, non)
        assert np.allclose(m, [1 / (1 + np.exp(-3)), 0.5, 1 / (1 + np.exp(3))])


def test_calibration_monotone_for_reversed_scale():
    m = A.calib([10, 20, 35, 60, 90], 15.0, 35.0, 60.0)  # low poverty: lower value = higher membership
    assert np.all(np.diff(m) < 0)


def test_quine_mccluskey_simple_cover():
    # f(a,b) = a  -> minterms 10, 11 -> single prime implicant "1-"
    covers = A.qm([2, 3], [], 2)
    assert covers == [[("1", "-")]]


def test_quine_mccluskey_with_remainders():
    # minterms 111, 110; remainder 101, 100 lets the parsimonious solution reduce to "1--"
    assert A.qm([7, 6], [5, 4], 3) == [[("1", "-", "-")]]


def test_necessity_and_sufficiency_scores():
    F = pd.DataFrame({c: [0.9, 0.8, 0.2] for c in COND})
    F["OUT"] = [0.8, 0.9, 0.1]
    nec = A.necessity(F, "OUT").set_index("condition")
    # consistency = sum(min(x, y)) / sum(y)
    assert np.isclose(nec.loc["EDU", "consistency"], (0.8 + 0.8 + 0.1) / 1.8)
    assert np.isclose(nec.loc["EDU", "coverage"], (0.8 + 0.8 + 0.1) / 1.9)


def test_annual_rate_of_reduction():
    # Halving in 7 years requires 100 * ln(2) / 7 = 9.90% a year; a met target requires 0.
    assert np.allclose(A.required_arr([140.0, 60.0], 70.0, 7), [100 * np.log(2) / 7, 0.0])
    assert np.isclose(A.required_arr([140.0], 70.0, 7)[0], 9.902, atol=1e-3)


def test_pace_classes():
    # target 70, observed pace 1.5% a year (maternal mortality)
    cur = [60.0, 70 * np.exp(0.07 * 1.0), 70 * np.exp(0.07 * 2.5), 300.0]
    assert list(A.pace_class(cur, 70.0, 1.5)) == ["Target met", "Within recent pace",
                                                  "Needs pace doubled", "Needs more than double"]
