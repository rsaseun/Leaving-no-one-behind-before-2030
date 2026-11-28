"""Figures 1-3 (greyscale, 600 dpi). Each function takes the results dictionary and an output path stem."""
import numpy as np
import pandas as pd

from .config import STRAT, OUTC, OUTQ, OBS, MM, set_style, save_figure, ADJUST_ITER
from .analysis import term_membership


def figure_1_social_gradients(R, path):
    """Gradient matrix: slope index of inequality as % of the mean, 11 indicators x 5 social determinants."""
    plt = set_style()
    G = R["gradients"]
    fig, ax = plt.subplots(figsize=(140 * MM, 92 * MM))
    M = G.pivot(index="outcome", columns="stratifier", values="rel_gap").loc[[v[0] for v in OUTC.values()], [v[0] for v in STRAT.values()]]
    Sg = G.pivot(index="outcome", columns="stratifier", values="sig").loc[M.index, M.columns]
    vmax = 100
    im = ax.imshow(np.clip(M.values, -vmax, vmax), cmap="Greys", vmin=-vmax * 0.35, vmax=vmax, aspect="auto")
    for i in range(M.shape[0]):
        for j in range(M.shape[1]):
            v = M.values[i, j]
            txt = f"{v:+.0f}" + ("*" if Sg.values[i, j] else "")
            ax.text(j, i, txt, ha="center", va="center", fontsize=6.5,
                    color="white" if v > 55 else "black", fontweight="bold" if Sg.values[i, j] else "normal")
    ax.set_xticks(range(M.shape[1])); ax.set_xticklabels(M.columns, rotation=0)
    ax.set_yticks(range(M.shape[0]))
    ax.set_yticklabels([f"{lab} ({OUTC[c][1]})" for lab, c in zip(M.index, [k for k in OUTC])])
    ax.tick_params(length=0)
    ax.set_xlabel("Countries ranked by social determinant (fractional rank, most to least disadvantaged)")
    for sp in ax.spines.values():
        sp.set_visible(False)
    cb = fig.colorbar(im, ax=ax, fraction=0.035, pad=0.02)
    cb.set_label("Relative gap: disadvantaged vs advantaged end (% of mean)", fontsize=6)
    cb.ax.tick_params(labelsize=6)
    save_figure(fig, path)


def figure_2_fsqca_xy(R, path):
    """Membership in the conservative fsQCA solution against membership in each outcome."""
    plt = set_style()
    from adjustText import adjust_text
    F, QCA = R["fsqca_calibrated"], R["fsqca"]
    fig, axs = plt.subplots(1, 2, figsize=(150 * MM, 70 * MM))
    for ax, out, lab in zip(axs, OUTQ, ["(a) Low under-five mortality", "(b) High UHC service coverage"]):
        P = [tuple(t["pattern"]) for t in QCA[out]["solutions"]["complex"]["terms"]]
        xm = np.max([term_membership(F, p) for p in P], axis=0)
        y = F[out].values
        ax.scatter(xm, y, s=10, facecolor="white", edgecolor="black", linewidth=0.6, zorder=3)
        ax.plot([0, 1], [0, 1], color="black", lw=0.6, ls="--")
        ax.axhline(0.5, color="0.6", lw=0.5); ax.axvline(0.5, color="0.6", lw=0.5)
        texts = []
        for c in F.index[(xm > 0.5) | (y > 0.8)]:
            i = list(F.index).index(c)
            texts.append(ax.text(xm[i], y[i], c.replace("São Tomé and Príncipe", "São Tomé & P.").replace("Congo, Rep.", "Congo")
                                 .replace("Gambia, The", "Gambia"), fontsize=5))
        adjust_text(texts, ax=ax, arrowprops=dict(arrowstyle="-", color="0.5", lw=0.3), expand=(1.2, 1.4),
                    time_lim=None, iter_lim=ADJUST_ITER)  # fixed iteration budget: identical layout on every machine
        s = QCA[out]["solutions"]["complex"]
        ax.set_title(f"{lab}\nconsistency {s['consistency']:.2f}, coverage {s['coverage']:.2f}", pad=10)
        ax.set_xlabel("Membership in solution (social configurations)"); ax.set_ylabel("Membership in outcome")
        ax.set_xlim(-0.02, 1.08); ax.set_ylim(-0.02, 1.08); ax.set_aspect("equal")
        ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    save_figure(fig, path)


def figure_3_required_acceleration(R, path):
    """Required annual rate of reduction to 2030 by country, marker shape by child-marriage tertile."""
    plt = set_style()
    d, gap = R["d"], R["policy_gap"]
    fig, axs = plt.subplots(1, 2, figsize=(170 * MM, 112 * MM), sharey=False)
    tert = pd.qcut(d["CHILDMAR"], 3, labels=["Low", "Middle", "High"])
    mk = {"Low": dict(marker="o", facecolor="white", edgecolor="black"),
          "Middle": dict(marker="s", facecolor="0.6", edgecolor="black"),
          "High": dict(marker="^", facecolor="black", edgecolor="black")}
    for ax, k, lab in zip(axs, ["U5MR", "MMR"], ["(a) Under-five mortality (target 25 per 1,000)",
                                                "(b) Maternal mortality (target 70 per 100,000)"]):
        g = gap.sort_values(k + "_ARR")
        yy = np.arange(len(g))
        for t, kw in mk.items():
            sel = (tert.loc[g.index] == t).values
            ax.scatter(g[k + "_ARR"].values[sel], yy[sel], s=13, linewidth=0.5, zorder=3, label=f"{t} child marriage", **kw)
        sel = tert.loc[g.index].isna().values
        ax.scatter(g[k + "_ARR"].values[sel], yy[sel], s=13, marker="x", color="0.4", linewidth=0.6, label="No data", zorder=3)
        ax.axvline(OBS[k], color="black", lw=0.8, ls="--")
        ax.axvline(2 * OBS[k], color="black", lw=0.6, ls=":")
        ax.text(OBS[k] - 0.15, len(g) + 0.3, f"recent pace {OBS[k]}%", fontsize=5.5, ha="right", va="bottom")
        ax.text(2 * OBS[k] + 0.15, len(g) + 0.3, f"doubled {2 * OBS[k]:.1f}%", fontsize=5.5, ha="left", va="bottom")
        ax.set_yticks(yy); ax.set_yticklabels([c.replace("São Tomé and Príncipe", "São Tomé & P.").replace("Central African Republic", "Central African Rep.")
                                               for c in g.index], fontsize=5)
        ax.set_ylim(-1, len(g) + 2.5)
        ax.set_xlabel("Required annual rate of reduction, 2023–2030 (%)")
        ax.set_title(lab)
        ax.grid(axis="x", color="0.85", lw=0.4)
        ax.spines[["top", "right"]].set_visible(False)
    axs[1].legend(loc="lower right", frameon=False)
    fig.tight_layout()
    save_figure(fig, path)
