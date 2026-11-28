"""Supporting table A4: Required annual rate of reduction by country.

Regenerates outputs/tables/Table_A4.csv and .docx from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, save_table  # noqa: E402
from sdg3_social_policy.tables import table_a4_policy_gap  # noqa: E402

if __name__ == "__main__":
    save_table(table_a4_policy_gap(load_results()), "Table_A4")
    print("Saved outputs/tables/Table_A4.csv and .docx")
