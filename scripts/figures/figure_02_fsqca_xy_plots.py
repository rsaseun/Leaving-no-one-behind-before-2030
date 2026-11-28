"""Figure 2: fsQCA solution membership versus outcome membership.

Regenerates outputs/figures/Figure_2.png and .tif (600 dpi) from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, FIG_DIR  # noqa: E402
from sdg3_social_policy.figures import figure_2_fsqca_xy  # noqa: E402

if __name__ == "__main__":
    figure_2_fsqca_xy(load_results(), FIG_DIR / "Figure_2")
    print("Saved", FIG_DIR / "Figure_2.png")
