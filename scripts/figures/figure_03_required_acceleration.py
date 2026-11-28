"""Figure 3: Required annual rate of reduction to 2030 by country.

Regenerates outputs/figures/Figure_3.png and .tif (600 dpi) from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, FIG_DIR  # noqa: E402
from sdg3_social_policy.figures import figure_3_required_acceleration  # noqa: E402

if __name__ == "__main__":
    figure_3_required_acceleration(load_results(), FIG_DIR / "Figure_3")
    print("Saved", FIG_DIR / "Figure_3.png")
