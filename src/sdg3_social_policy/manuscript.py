"""Numbers quoted in the manuscript, and a function that checks a fresh run against them.

Each entry: key -> (description, manuscript value, tolerance, function of the results dictionary).
Values are compared after rounding at the precision used in the text; the tolerance allows for that rounding.
"""
import numpy as np
import pandas as pd


def _g(R, outcome, f):
    G = R["gradients"]
    return f(G.loc[G.code_o == outcome, "rel_gap"])


def _sol(R, outcome, kind, field):
    return R["fsqca"][outcome]["solutions"][kind][field]


def _term(R, outcome, term, field, kind="complex"):
    for t in R["fsqca"][outcome]["solutions"][kind]["terms"]:
        if t["term"] == term:
            return t[field]
    return np.nan


def _cls(R, ind, cls, field):
    for r in R["policy_gap_summary"][ind]:
        if r[f"{ind}_class"] == cls:
            return r[field]
    return 0


EXPECTED = {
    # Results: social gradients
    "n_countries": ("Countries analysed", 48, 0, lambda R: R["headline"]["n"]),
    "n_gradients": ("Gradients estimated (5 determinants x 11 indicators)", 55, 0, lambda R: R["headline"]["n_cells"]),
    "n_sig": ("Statistically significant gradients", 37, 0, lambda R: R["headline"]["n_sig"]),
    "n_sig_pos": ("Significant gradients disadvantaging the disadvantaged end", 35, 0, lambda R: R["headline"]["n_sig_pos"]),
    "u5mr_min": ("Under-five mortality gradient, lowest (% of mean)", 56, 0.5, lambda R: _g(R, "U5MR", min)),
    "u5mr_max": ("Under-five mortality gradient, highest (% of mean)", 79, 0.5, lambda R: _g(R, "U5MR", max)),
    "mmr_min": ("Maternal mortality gradient, lowest (% of mean)", 69, 0.5, lambda R: _g(R, "MMR", min)),
    "mmr_max": ("Maternal mortality gradient, highest (% of mean; food insecurity)", 115, 0.5, lambda R: _g(R, "MMR", max)),
    "abr_childmar": ("Adolescent births gradient by child marriage (% of mean)", 96, 0.5,
                     lambda R: R["gradients"].query("code_o == 'ABR' and code_s == 'CHILDMAR'").rel_gap.iloc[0]),
    "sci_min": ("Service coverage gradient, lowest (% of mean)", 26, 0.5, lambda R: _g(R, "SCI", min)),
    "sci_max": ("Service coverage gradient, highest (% of mean)", 58, 0.5, lambda R: _g(R, "SCI", max)),
    "dtp3_min": ("Immunisation gradient, lowest (% of mean)", 5, 0.5, lambda R: _g(R, "DTP3", min)),
    "dtp3_max": ("Immunisation gradient, highest (% of mean)", 21, 0.5, lambda R: _g(R, "DTP3", max)),
    "finhard_excl": ("Financial hardship gradient by political exclusion (% of mean)", 83, 0.5,
                     lambda R: R["gradients"].query("code_o == 'FINHARD' and code_s == 'EXCL_EPR'").rel_gap.iloc[0]),
    "pw_corr": ("Correlation of equal- and population-weighted gradients", 0.81, 0.005,
                lambda R: float(np.corrcoef(R["gradients"].rel_gap, R["gradients"].rel_gap_pw)[0, 1])),
    "nigeria_pop_share": ("Nigeria's share of regional population (%)", 18, 0.5,
                          lambda R: 100 * R["d"].POP_M.max() / R["d"].POP_M.sum()),
    # Results: fsQCA
    "n_qca": ("Countries with complete fsQCA data", 40, 0, lambda R: R["headline"]["n_qca"]),
    "nec_max_lowu5": ("Highest necessity consistency for low under-five mortality (low child marriage)", 0.80, 0.005,
                      lambda R: max(r["consistency"] for r in R["fsqca"]["LOWU5"]["necessity"])),
    "lowu5_n_terms": ("Sufficient configurations for low under-five mortality", 5, 0,
                      lambda R: len(R["fsqca"]["LOWU5"]["solutions"]["complex"]["terms"])),
    "lowu5_cons": ("Solution consistency, low under-five mortality", 0.89, 0.005, lambda R: _sol(R, "LOWU5", "complex", "consistency")),
    "lowu5_cov": ("Solution coverage, low under-five mortality", 0.58, 0.005, lambda R: _sol(R, "LOWU5", "complex", "coverage")),
    "hiuhc_cons": ("Solution consistency, high service coverage", 0.94, 0.005, lambda R: _sol(R, "HIUHC", "complex", "consistency")),
    "hiuhc_cov": ("Solution coverage, high service coverage", 0.48, 0.005, lambda R: _sol(R, "HIUHC", "complex", "coverage")),
    "hiuhc_b1_cons": ("Consistency of EDU*NOCM*INCL (high service coverage)", 0.94, 0.005,
                      lambda R: _term(R, "HIUHC", "EDU*NOCM*INCL", "consistency")),
    "hiuhc_b1_uniq": ("Unique coverage of EDU*NOCM*INCL (high service coverage)", 0.23, 0.005,
                      lambda R: _term(R, "HIUHC", "EDU*NOCM*INCL", "unique_coverage")),
    "neg_lowu5_cons": ("Parsimonious solution consistency, high under-five mortality", 0.80, 0.005,
                       lambda R: _sol(R, "LOWU5_neg", "parsimonious", "consistency")),
    "neg_lowu5_cov": ("Parsimonious solution coverage, high under-five mortality", 0.75, 0.005,
                      lambda R: _sol(R, "LOWU5_neg", "parsimonious", "coverage")),
    # Results: 2030 acceleration
    "mmr_met": ("Countries that have met the maternal mortality target", 3, 0, lambda R: _cls(R, "MMR", "Target met", "n")),
    "mmr_more_than_double": ("Countries needing more than double the recent pace (maternal mortality)", 45, 0,
                             lambda R: _cls(R, "MMR", "Needs more than double", "n")),
    "mmr_median_arr": ("Median required annual rate of reduction, maternal mortality (%)", 19.6, 0.05,
                       lambda R: R["policy_gap_summary"]["MMR_median_ARR"]),
    "u5mr_met": ("Countries that have met the under-five mortality target", 4, 0, lambda R: _cls(R, "U5MR", "Target met", "n")),
    "u5mr_more_than_double": ("Countries needing more than double the recent pace (under-five mortality)", 32, 0,
                              lambda R: _cls(R, "U5MR", "Needs more than double", "n")),
    "u5mr_more_than_double_pop": ("Population share of those countries (%)", 78, 0.5,
                                  lambda R: _cls(R, "U5MR", "Needs more than double", "pop_share")),
    "u5mr_median_arr": ("Median required annual rate of reduction, under-five mortality (%)", 12.0, 0.05,
                        lambda R: R["policy_gap_summary"]["U5MR_median_ARR"]),
    "u5mr_arr_cm_high": ("Median required rate, high child marriage tercile (%)", 15.7, 0.05,
                         lambda R: R["policy_gap_summary"]["U5MR_ARR_by_CHILDMAR"]["high"]),
    "u5mr_arr_cm_low": ("Median required rate, low child marriage tercile (%)", 7.0, 0.05,
                        lambda R: R["policy_gap_summary"]["U5MR_ARR_by_CHILDMAR"]["low"]),
    "u5mr_arr_fs_low": ("Median required rate, low female schooling tercile (%)", 14.7, 0.05,
                        lambda R: R["policy_gap_summary"]["U5MR_ARR_by_FSCH"]["low"]),
    "u5mr_arr_fs_high": ("Median required rate, high female schooling tercile (%)", 5.7, 0.05,
                         lambda R: R["policy_gap_summary"]["U5MR_ARR_by_FSCH"]["high"]),
    "u5mr_rho_min": ("Smallest absolute correlation of determinants with required rate (under-five)", 0.40, 0.005,
                     lambda R: min(abs(v) for v in R["policy_gap_summary"]["U5MR_rho"].values())),
    "u5mr_rho_max": ("Largest absolute correlation of determinants with required rate (under-five)", 0.54, 0.005,
                     lambda R: max(abs(v) for v in R["policy_gap_summary"]["U5MR_rho"].values())),
}


def check_against_manuscript(R):
    """Return a DataFrame comparing every quoted number with the value reproduced from R."""
    rows = []
    for key, (desc, expected, tol, f) in EXPECTED.items():
        got = float(f(R))
        rows.append(dict(key=key, description=desc, manuscript=expected, reproduced=round(got, 4),
                         tolerance=tol, match=bool(abs(got - expected) <= tol + 1e-9)))
    return pd.DataFrame(rows)
