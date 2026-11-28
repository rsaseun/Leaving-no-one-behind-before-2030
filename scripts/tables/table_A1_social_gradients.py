"""Supporting table A1: All 55 social gradients with bootstrap CIs (equal and population weights).

Regenerates outputs/tables/Table_A1.csv and .docx from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, save_table  # noqa: E402
from sdg3_social_policy.tables import table_a1_social_gradients  # noqa: E402

if __name__ == "__main__":
    save_table(table_a1_social_gradients(load_results()), "Table_A1")
    print("Saved outputs/tables/Table_A1.csv and .docx")
