"""Supporting table A2: fsQCA necessity analysis.

Regenerates outputs/tables/Table_A2.csv and .docx from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, save_table  # noqa: E402
from sdg3_social_policy.tables import table_a2_necessity  # noqa: E402

if __name__ == "__main__":
    save_table(table_a2_necessity(load_results()), "Table_A2")
    print("Saved outputs/tables/Table_A2.csv and .docx")
