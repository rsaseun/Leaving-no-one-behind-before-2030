"""Analysis for 'Leaving no one behind before 2030' (Journal of Public Health Policy submission).

1. Cross-national social gradients: slope index of inequality (SII) of 11 SDG 3 target indicators across countries
   ranked by five social determinants; equal country weights (main) and population weights (sensitivity);
   bootstrap 95% confidence intervals.
2. Fuzzy-set qualitative comparative analysis (fsQCA): necessity tests, truth tables and Quine-McCluskey
   minimisation for low under-five mortality and high UHC service coverage (and their negations).
3. 2030 acceleration: required annual rate of reduction (ARR) for maternal, under-five and neonatal mortality,
   compared with the recent observed pace and across social profiles.
"""
import itertools
import json

import numpy as np
import pandas as pd
from scipy import stats

from .config import STRAT, OUTC, COND, OUTQ, CONS_CUT, PRI_CUT, FREQ_CUT, YEARS, TARGET, OBS, SEED_BOOTSTRAP, N_BOOT

CN = list(COND)


# ------------------------------------------------------------------ 1. social gradients
def ridit(x, w, disadvantaged_high):
    """Weighted fractional rank: 0 = most disadvantaged country, 1 = most advantaged."""
    order = np.argsort(-x if disadvantaged_high else x, kind="mergesort")
    ws = w[order] / w.sum()
    cum = np.cumsum(ws) - ws / 2
    r = np.empty_like(cum); r[order] = cum
    return r


def sii(y, x, w, dis_high, adverse):
    """Slope index of inequality; returns (gap, gap as % of mean, prediction at rank 0, prediction at rank 1)."""
    r = ridit(x, w, dis_high)
    X = np.column_stack([np.ones_like(r), r])
    W = np.diag(w / w.sum())
    b = np.linalg.solve(X.T @ W @ X, X.T @ W @ y)
    pred0, pred1 = b[0], b[0] + b[1]
    gap = (pred0 - pred1) if adverse else (pred1 - pred0)  # positive = disadvantaged end fares worse
    mean = np.average(y, weights=w)
    return gap, 100 * gap / mean, pred0, pred1


def social_gradients(d):
    pop = d["POP_M"]
    rng = np.random.default_rng(SEED_BOOTSTRAP)
    rows = []
    for s, (slab, dis_high) in STRAT.items():
        for o, (olab, tgt, adv) in OUTC.items():
            m = d[[s, o]].notna().all(axis=1)
            y, x, w = d.loc[m, o].values.astype(float), d.loc[m, s].values.astype(float), pop[m].values.astype(float)
            ones = np.ones_like(w)
            gap, rel, p0, p1 = sii(y, x, ones, dis_high, adv)
            gap_pw, rel_pw, _, _ = sii(y, x, w, dis_high, adv)
            bs, bsw = [], []
            n = len(y)
            for _ in range(N_BOOT):
                i = rng.integers(0, n, n)
                bs.append(sii(y[i], x[i], ones[i], dis_high, adv)[1])
                bsw.append(sii(y[i], x[i], w[i], dis_high, adv)[1])
            lo, hi = np.percentile(bs, [2.5, 97.5])
            lo_pw, hi_pw = np.percentile(bsw, [2.5, 97.5])
            rho = stats.spearmanr(x, y).correlation * (1 if (dis_high == adv) else -1)
            rows.append(dict(stratifier=slab, code_s=s, outcome=olab, target=tgt, code_o=o, n=n, gap=gap, rel_gap=rel,
                             lo=lo, hi=hi, sig=(lo > 0) or (hi < 0), pred_disadv=p0, pred_adv=p1, rho_unweighted=rho,
                             rel_gap_pw=rel_pw, lo_pw=lo_pw, hi_pw=hi_pw, sig_pw=(lo_pw > 0) or (hi_pw < 0)))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ 2. fsQCA
def calib(x, full, cross, non):
    """Direct calibration: log-odds +3 at full membership, 0 at the crossover, -3 at full non-membership."""
    x = np.asarray(x, float)
    dev = x - cross
    if full > non:
        lo = np.where(dev >= 0, dev * 3 / (full - cross), dev * 3 / (cross - non))
    else:
        lo = np.where(dev <= 0, -dev * 3 / (cross - full), -dev * 3 / (non - cross))
    return 1 / (1 + np.exp(-lo))


def calibrate(d):
    cvars = [v[0] for v in COND.values()]
    Q = d[cvars + ["U5MR", "SCI"]].dropna().copy()
    F = pd.DataFrame(index=Q.index)
    for k, (v, f, c, nn) in {**COND, **OUTQ}.items():
        F[k] = calib(Q[v], f, c, nn)
    return F.clip(0.001, 0.999)


def necessity(F, out):
    res = []
    for c in CN:
        for neg in (False, True):
            x = 1 - F[c] if neg else F[c]
            y = F[out]
            res.append(dict(condition=("~" if neg else "") + c, consistency=np.minimum(x, y).sum() / y.sum(),
                            coverage=np.minimum(x, y).sum() / x.sum()))
    return pd.DataFrame(res)


def truth_table(F, out, cons_cut=CONS_CUT, pri_cut=PRI_CUT, freq=FREQ_CUT):
    rows = []
    for combo in itertools.product([0, 1], repeat=len(CN)):
        mem = np.ones(len(F))
        for c, v in zip(CN, combo):
            mem = np.minimum(mem, F[c] if v else 1 - F[c])
        n = int((mem > 0.5).sum())
        y = F[out].values
        inc = np.minimum(mem, y).sum() / mem.sum()
        pri = (np.minimum(mem, y).sum() - np.minimum.reduce([mem, y, 1 - y]).sum()) / \
              (mem.sum() - np.minimum.reduce([mem, y, 1 - y]).sum())
        cases = list(F.index[mem > 0.5])
        rows.append(dict(**{c: v for c, v in zip(CN, combo)}, n=n, consistency=inc, PRI=pri, cases="; ".join(cases)))
    tt = pd.DataFrame(rows)
    tt["OUT"] = np.where(tt.n < freq, np.nan, ((tt.consistency >= cons_cut) & (tt.PRI >= pri_cut)).astype(float))
    return tt


def qm(minterms, dontcares, nvar):
    """Quine-McCluskey prime implicants and every exact minimal cover (fewest implicants, then fewest literals).

    All tied minimal covers are returned in a fixed (sorted) order so that results never depend on Python's
    set iteration order; ``solve`` chooses among them by a documented rule.
    """
    terms = set(minterms) | set(dontcares)
    current = {tuple(format(m, f"0{nvar}b")) for m in terms}
    primes = set()
    while current:
        nxt, used = set(), set()
        for a, b in itertools.combinations(sorted(current), 2):
            diff = [i for i in range(nvar) if a[i] != b[i]]
            if len(diff) == 1:
                t = list(a); t[diff[0]] = "-"; nxt.add(tuple(t)); used |= {a, b}
        primes |= current - used
        current = nxt

    def covers(p, m):
        s = format(m, f"0{nvar}b")
        return all(pc in ("-", sc) for pc, sc in zip(p, s))
    primes = sorted(p for p in primes if any(covers(p, m) for m in minterms))
    for k in range(1, len(primes) + 1):
        found = [(sum(c != "-" for p in comb for c in p), comb) for comb in itertools.combinations(primes, k)
                 if all(any(covers(p, m) for p in comb) for m in minterms)]
        if found:
            lit = min(f[0] for f in found)
            return [list(comb) for n, comb in found if n == lit]
    return [[]]


def term_str(p):
    return "*".join(("" if v == "1" else "~") + c for v, c in zip(p, CN) if v != "-")


def term_membership(F, p):
    mem = np.ones(len(F))
    for v, c in zip(p, CN):
        if v != "-":
            mem = np.minimum(mem, F[c] if v == "1" else 1 - F[c])
    return mem


def solve(F, out):
    tt = truth_table(F, out)
    idx = lambda r: int("".join(str(int(r[c])) for c in CN), 2)  # noqa: E731
    pos = [idx(r) for _, r in tt[tt.OUT == 1].iterrows()]
    rem = [idx(r) for _, r in tt[tt.OUT.isna()].iterrows()]
    sols = {}
    y = F[out].values

    def fit(P):
        allm = np.max([term_membership(F, p) for p in P], axis=0) if P else np.zeros(len(F))
        return np.minimum(allm, y).sum() / y.sum(), np.minimum(allm, y).sum() / max(allm.sum(), 1e-12)
    for name, dc in [("complex", []), ("parsimonious", rem)]:
        models = qm(pos, dc, len(CN))
        # Tie rule for equally minimal models: highest solution coverage, then consistency, then pattern order.
        P = sorted(models, key=lambda M: (-fit(M)[0], -fit(M)[1], ["".join(p) for p in M]))[0]
        terms = []
        for p in P:
            m = term_membership(F, p)
            terms.append(dict(term=term_str(p), pattern="".join(p), consistency=np.minimum(m, y).sum() / m.sum(),
                              raw_coverage=np.minimum(m, y).sum() / y.sum(),
                              cases="; ".join(F.index[(m > 0.5) & (y > 0.5)])))
        allm = np.max([term_membership(F, p) for p in P], axis=0) if P else np.zeros(len(F))
        for t in terms:
            others = [term_membership(F, tuple(o["pattern"])) for o in terms if o is not t]
            om = np.max(others, axis=0) if others else np.zeros(len(F))
            t["unique_coverage"] = (np.minimum(allm, y).sum() - np.minimum(om, y).sum()) / y.sum()
        terms.sort(key=lambda t: (-t["raw_coverage"], t["pattern"]))  # report terms by raw coverage
        sols[name] = dict(terms=terms, n_tied_models=len(models), consistency=float(np.minimum(allm, y).sum() / allm.sum()) if P else np.nan,
                          coverage=float(np.minimum(allm, y).sum() / y.sum()) if P else np.nan)
    return tt, sols


def fsqca(F):
    QCA, tables = {}, {}
    for out in OUTQ:
        tt, sols = solve(F, out)
        nec = necessity(F, out)
        tables[f"truth_table_{out}"] = tt
        tables[f"necessity_{out}"] = nec
        QCA[out] = dict(solutions=sols, necessity=nec.to_dict("records"), n_cases=len(F),
                        n_positive_rows=int((tt.OUT == 1).sum()), n_remainders=int(tt.OUT.isna().sum()))
        Fn = F.copy(); Fn[out] = 1 - F[out]  # negated outcome: configurations of high mortality / low coverage
        ttn, solsn = solve(Fn, out)
        QCA[out + "_neg"] = dict(solutions=solsn, n_positive_rows=int((ttn.OUT == 1).sum()))
    return QCA, tables


# ------------------------------------------------------------------ 3. 2030 acceleration
def required_arr(current, target, years=YEARS):
    """Annual rate of reduction (% a year) needed to move from current to target in the given years; 0 if met."""
    current = np.asarray(current, float)
    return np.where(current <= target, 0.0, 100 * np.log(current / target) / years)


def pace_class(current, target, observed):
    """Classify required acceleration against the recent observed pace (% a year)."""
    arr = required_arr(current, target)
    current = np.asarray(current, float)
    return np.select([current <= target, arr <= observed, arr <= 2 * observed],
                     ["Target met", "Within recent pace", "Needs pace doubled"], "Needs more than double")


def policy_gap(d):
    pop = d["POP_M"]
    gap = pd.DataFrame(index=d.index)
    for k, t in TARGET.items():
        gap[k] = d[k]
        gap[k + "_ARR"] = required_arr(d[k], t)
        gap[k + "_class"] = pace_class(d[k], t, OBS[k])
    gap["POP_M"] = pop
    for s in STRAT:
        gap[s] = d[s]
    summ = {}
    for k in TARGET:
        c = gap.groupby(k + "_class").agg(n=("POP_M", "size"), pop=("POP_M", "sum"))
        c["pop_share"] = 100 * c["pop"] / pop.sum()
        summ[k] = c.reset_index().to_dict("records")
        summ[k + "_rho"] = {s: float(stats.spearmanr(gap[s], gap[k + "_ARR"], nan_policy="omit").correlation) for s in STRAT}
        summ[k + "_median_ARR"] = float(gap.loc[gap[k + "_ARR"] > 0, k + "_ARR"].median())
        for s in ["CHILDMAR", "FSCH"]:
            t = pd.qcut(gap[s], 3, labels=["low", "mid", "high"])
            summ[f"{k}_ARR_by_{s}"] = gap.groupby(t, observed=True)[k + "_ARR"].median().to_dict()
    return gap, summ


# ------------------------------------------------------------------ pipeline
def run_analysis(d, geo=None):
    """Run all three analyses and return a results dictionary used by the figure and table scripts (geo unused)."""
    G = social_gradients(d)
    F = calibrate(d)
    QCA, qtabs = fsqca(F)
    gap, summ = policy_gap(d)
    H = dict(n=len(d), pop_total=float(d["POP_M"].sum()), n_qca=len(F),
             top_gradients=G.sort_values("rel_gap", ascending=False).head(12)[["stratifier", "outcome", "rel_gap", "lo", "hi"]].round(1).to_dict("records"),
             n_sig=int(G.sig.sum()), n_sig_pos=int(((G.sig) & (G.rel_gap > 0)).sum()), n_cells=len(G),
             sig_by_strat=G.groupby("stratifier").apply(lambda x: int((x.sig & (x.rel_gap > 0)).sum())).to_dict(),
             median_rel_by_strat=G.groupby("stratifier").rel_gap.median().round(1).to_dict())
    return dict(d=d, gradients=G, fsqca_calibrated=F, fsqca=QCA, fsqca_tables=qtabs, policy_gap=gap,
                policy_gap_summary=summ, headline=H)


def save_results(R, out_dir):
    """Write the numerical results (CSV/JSON) that the manuscript quotes."""
    res = out_dir / "results"
    res.mkdir(parents=True, exist_ok=True)
    R["gradients"].to_csv(res / "gradients.csv", index=False)
    R["fsqca_calibrated"].round(3).to_csv(res / "fsqca_calibrated.csv")
    for k, t in R["fsqca_tables"].items():
        t.to_csv(res / f"{k}.csv", index=False)
    json.dump(R["fsqca"], open(res / "fsqca.json", "w"), indent=1, default=float)
    R["policy_gap"].to_csv(res / "policy_gap.csv")
    json.dump(R["policy_gap_summary"], open(res / "policy_gap.json", "w"), indent=1, default=float)
    json.dump(R["headline"], open(res / "headline.json", "w"), indent=1, default=float)
