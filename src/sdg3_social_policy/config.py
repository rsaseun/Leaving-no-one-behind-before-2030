"""Paths, constants and plotting style shared by the analysis, figure and table modules."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"
DPI = 600
MM = 1 / 25.4
SEED_BOOTSTRAP = 2030
N_BOOT = 2000

# Social determinants used to rank countries: code -> (label, higher value = more disadvantaged)
STRAT = {
    "POV": ("Extreme poverty", True),
    "FSCH": ("Female schooling", False),
    "CHILDMAR": ("Child marriage", True),
    "FIES": ("Food insecurity", True),
    "EXCL_EPR": ("Political exclusion", True),
}
# SDG 3 target indicators: code -> (label, SDG indicator, adverse outcome?)
OUTC = {
    "MMR": ("Maternal mortality", "3.1.1", True),
    "SBA": ("Skilled birth attendance", "3.1.2", False),
    "U5MR": ("Under-five mortality", "3.2.1", True),
    "NMR": ("Neonatal mortality", "3.2.2", True),
    "HIV": ("HIV incidence", "3.3.1", True),
    "TB": ("Tuberculosis incidence", "3.3.2", True),
    "FP": ("Family planning satisfied", "3.7.1", False),
    "ABR": ("Adolescent births", "3.7.2", True),
    "SCI": ("UHC service coverage", "3.8.1", False),
    "FINHARD": ("Financial hardship", "3.8.2", True),
    "DTP3": ("DTP3 immunisation", "3.b.1", False),
}
# fsQCA calibration anchors: condition -> (variable, full membership, crossover, full non-membership)
COND = {
    "EDU": ("FSCH", 7.0, 4.5, 2.5),
    "NOPOV": ("POV", 15.0, 35.0, 60.0),
    "NOCM": ("CHILDMAR", 20.0, 33.0, 50.0),
    "FOOD": ("FIES", 40.0, 60.0, 80.0),
    "INCL": ("EXCL_EPR", 5.0, 20.0, 40.0),
}
COND_LAB = {"EDU": "Female schooling", "NOPOV": "Low poverty", "NOCM": "Low child marriage", "FOOD": "Food security",
            "INCL": "Political inclusion"}
OUTQ = {"LOWU5": ("U5MR", 35.0, 50.0, 80.0), "HIUHC": ("SCI", 60.0, 48.0, 38.0)}
CONS_CUT, PRI_CUT, FREQ_CUT = 0.80, 0.65, 1
# 2030 acceleration
YEARS = 7  # latest estimates refer to 2023; target year 2030
TARGET = {"MMR": 70.0, "U5MR": 25.0, "NMR": 12.0}
OBS = {"MMR": 1.5, "U5MR": 3.2, "NMR": 3.2}  # recent observed pace (% a year): global MMR since 2016; SSA U5MR 2015-2023


def set_style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 7, "axes.titlesize": 7.5, "axes.labelsize": 7,
                         "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 6.5, "axes.linewidth": 0.6,
                         "xtick.major.width": 0.5, "ytick.major.width": 0.5, "savefig.dpi": DPI})
    for fam in ["Arial", "Liberation Sans", "Helvetica"]:
        if any(fam in f.name for f in font_manager.fontManager.ttflist):
            plt.rcParams["font.family"] = fam
            break
    return plt


def save_figure(fig, path):
    """Save a figure as 600-dpi PNG and LZW-compressed TIFF (same stem)."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path.with_suffix(".png"), dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.03)
    fig.savefig(path.with_suffix(".tif"), dpi=DPI, facecolor="white", bbox_inches="tight", pad_inches=0.03,
                pil_kwargs={"compression": "tiff_lzw"})
    plt.close(fig)

# adjustText label placement: a fixed iteration budget (not the default 1-second time limit) keeps figures identical across runs
ADJUST_ITER = 300
