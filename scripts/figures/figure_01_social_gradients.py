"""Figure 1: Social gradients in 11 SDG 3 indicators (slope index of inequality, % of mean).

Regenerates outputs/figures/Figure_1.png and .tif (600 dpi) from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, FIG_DIR  # noqa: E402
from sdg3_social_policy.figures import figure_1_social_gradients  # noqa: E402

if __name__ == "__main__":
    figure_1_social_gradients(load_results(), FIG_DIR / "Figure_1")
    print("Saved", FIG_DIR / "Figure_1.png")
