"""Tables for the manuscript (Tables 1-2) and supporting result tables (A1-A4).

Each function returns a dict: label, title, df, note, widths (cm), and is saved as CSV and in an editable Word file.
"""
import pandas as pd

from .config import COND, COND_LAB, TARGET

CN = list(COND)


def _lits(term):
    out = {}
    for t in term.split("*"):
        out[t.lstrip("~")] = 0 if t.startswith("~") else 1
    return out


def table_1_configurations(R):
    """Configurations of social conditions sufficient for low under-five mortality (A) and high UHC coverage (B)."""
    Q = R["fsqca"]
    cols, meta = [], []
    for out, lab in [("LOWU5", "Low under-five mortality"), ("HIUHC", "High service coverage")]:
        comp = Q[out]["solutions"]["complex"]; pars = Q[out]["solutions"]["parsimonious"]
        P = [_lits(t["term"]) for t in pars["terms"]]
        for k, t in enumerate(comp["terms"], 1):
            L = _lits(t["term"])
            compat = [p for p in P if all(L.get(c, v) == v for c, v in p.items()) and all(c in L for c in p)]
            if not compat:
                compat = [p for p in P if all(L.get(c, v) == v for c, v in p.items())]
            core = {c for p in compat for c in p if c in L}
            col = {}
            for c in CN:
                if c not in L:
                    col[c] = ""
                elif L[c] == 1:
                    col[c] = "●" if c in core else "•"
                else:
                    col[c] = "⊗" if c in core else "⊘"
            col["Consistency"] = f"{t['consistency']:.2f}"; col["Raw coverage"] = f"{t['raw_coverage']:.2f}"
            col["Unique coverage"] = f"{t['unique_coverage']:.2f}"
            col["Typical cases"] = t["cases"].replace("São Tomé and Príncipe", "São Tomé and P.")
            cols.append((f"{'A' if out == 'LOWU5' else 'B'}{k}", col))
        meta.append((lab, comp["consistency"], comp["coverage"]))
    rows = [[COND_LAB[c]] + [col[c] for _, col in cols] for c in CN]
    for k in ["Consistency", "Raw coverage", "Unique coverage"]:
        rows.append([k] + [col[k] for _, col in cols])
    df = pd.DataFrame(rows, columns=["Condition"] + [n for n, _ in cols])
    nA = sum(1 for n, _ in cols if n[0] == "A"); nB = len(cols) - nA
    cases = "; ".join(f"{n}: {col['Typical cases']}" for n, col in cols)
    note = (f"Note: A1–A{nA}, configurations for low under-five mortality (solution consistency {meta[0][1]:.2f}, coverage "
            f"{meta[0][2]:.2f}); B1–B{nB}, configurations for high universal health coverage service coverage (consistency "
            f"{meta[1][1]:.2f}, coverage {meta[1][2]:.2f}). ● core condition present; • peripheral condition present; ⊗ core "
            f"condition absent; ⊘ peripheral condition absent; blank, condition does not matter. Core conditions also appear in "
            f"the parsimonious solution. n = {R['headline']['n_qca']} countries. Typical cases: {cases}.")
    return dict(label="Table 1", title="Configurations of social conditions sufficient for low under-five mortality and high service coverage",
                df=df, note=note, widths=[3.4] + [1.6] * (df.shape[1] - 1), symbol_cols=tuple(range(1, df.shape[1])))


POLICY = pd.DataFrame([
    ["Girls' schooling and ending child marriage",
     "Gradients up to 96% of the mean (adolescent births) and 79% (under-five mortality); female schooling is core in four of five pathways to low child mortality; low schooling is part of two of three pathways to high mortality",
     "Free secondary schooling; enforce minimum marriage age of 18; transfers conditional on girls' school attendance",
     "Chad, Niger, Mali, Guinea, Central African Republic, South Sudan, Burkina Faso",
     "Child marriage (target 5.3.1); female secondary completion; adolescent births"],
    ["Food and income security",
     "Steepest maternal mortality gradient (115% of mean); food security is core in four of five pathways; food insecurity with child marriage leads to high mortality",
     "Shock-responsive cash transfers; school feeding; nutrition support linked to antenatal and child care",
     "Democratic Republic of the Congo, Liberia, Madagascar, Zimbabwe, Central African Republic",
     "Food insecurity (2.1.2); extreme poverty; stunting"],
    ["Inclusive resource allocation",
     "Only determinant graded for financial hardship (83%); inclusion is part of the dominant pathway to high coverage; exclusion with low schooling leads to high mortality",
     "Equity-based budget formulas for excluded regions; free maternal and child care at point of use; community health workers recruited locally",
     "Central African Republic, Côte d'Ivoire, Guinea, Sudan, Togo, Chad",
     "Financial hardship (3.8.2); service coverage by region and group"],
    ["Social-gradient monitoring",
     "Gradients are steep for survival but shallow for immunisation, showing that programme design can weaken the link between social position and health",
     "Report gradients by social determinant for each target in Voluntary National Reviews; disaggregate routine data by sex, region and group",
     "All countries; African Union and regional economic communities",
     "Slope index of inequality by determinant for each health target"],
], columns=["Policy lever", "Evidence from this study", "Instruments", "Priority countries (examples)", "Indicators to monitor"])


def table_2_policy_portfolio(R):
    """Social policy portfolio derived from the gradients, configurations and acceleration analysis (text table)."""
    return dict(label="Table 2", title="A social policy portfolio for the health targets before 2030", df=POLICY.copy(),
                note="Note: Priority countries are examples drawn from the configurations and gradients in this study; selection "
                     "for programmes should use national and subnational data.", widths=[3.6, 6.4, 5.4, 4.6, 4.4])


def table_a1_social_gradients(R):
    G = R["gradients"]
    df = pd.DataFrame({"Social determinant": G.stratifier, "Indicator": G.outcome, "SDG target": G.target, "n": G.n,
                       "Gap (% of mean)": G.rel_gap.round(1), "95% CI": [f"{a:.1f} to {b:.1f}" for a, b in zip(G.lo, G.hi)],
                       "Population-weighted gap (%)": G.rel_gap_pw.round(1),
                       "95% CI (weighted)": [f"{a:.1f} to {b:.1f}" for a, b in zip(G.lo_pw, G.hi_pw)]})
    return dict(label="Table A1", title="Social gradients: slope index of inequality as a percentage of the mean (all 55 pairs)",
                df=df, note="Positive values: the socially disadvantaged end fares worse. Bootstrap 95% CIs (2,000 resamples).",
                widths=[3.4, 4.0, 1.8, 1.0, 2.4, 3.0, 2.8, 3.2])


def table_a2_necessity(R):
    rows = []
    for out in ["LOWU5", "HIUHC"]:
        for r in R["fsqca"][out]["necessity"]:
            rows.append([out, r["condition"], round(r["consistency"], 3), round(r["coverage"], 3)])
    df = pd.DataFrame(rows, columns=["Outcome", "Condition", "Consistency", "Coverage"])
    return dict(label="Table A2", title="Necessity analysis (threshold: consistency ≥ 0.90)", df=df,
                note="LOWU5, low under-five mortality; HIUHC, high service coverage; ~, absence of the condition.",
                widths=[3.0, 3.0, 3.0, 3.0])


def table_a3_truth_tables(R):
    frames = []
    for out in ["LOWU5", "HIUHC"]:
        tt = R["fsqca_tables"][f"truth_table_{out}"].copy()
        tt = tt[tt.n > 0].sort_values(["OUT", "consistency"], ascending=False)
        tt.insert(0, "Outcome", out)
        frames.append(tt)
    df = pd.concat(frames)
    df["consistency"] = df.consistency.round(3); df["PRI"] = df.PRI.round(3)
    return dict(label="Table A3", title="Truth tables (rows with at least one case)", df=df,
                note="OUT = 1 when consistency ≥ 0.80 and PRI ≥ 0.65.", widths=[1.6] + [1.2] * 5 + [0.8, 1.6, 1.2, 1.0, 9.0])


def table_a4_policy_gap(R):
    g = R["policy_gap"]
    df = pd.DataFrame({"Country": g.index})
    for k in TARGET:
        df[f"{k}"] = g[k].round(1).values
        df[f"{k} required ARR (%)"] = g[k + "_ARR"].round(1).values
        df[f"{k} class"] = g[k + "_class"].values
    return dict(label="Table A4", title="Required annual rate of reduction (ARR), 2023–2030, by country", df=df,
                note="ARR = 100 × ln(current/target)/7. Classes compare the required ARR with the recent observed pace.",
                widths=[3.6] + [1.4, 1.8, 3.0] * 3)


TABLES = {
    "Table_1": table_1_configurations,
    "Table_2": table_2_policy_portfolio,
    "Table_A1": table_a1_social_gradients,
    "Table_A2": table_a2_necessity,
    "Table_A3": table_a3_truth_tables,
    "Table_A4": table_a4_policy_gap,
}
