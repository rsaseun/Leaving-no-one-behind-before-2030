"""Supporting table A3: fsQCA truth tables.

Regenerates outputs/tables/Table_A3.csv and .docx from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, save_table  # noqa: E402
from sdg3_social_policy.tables import table_a3_truth_tables  # noqa: E402

if __name__ == "__main__":
    save_table(table_a3_truth_tables(load_results()), "Table_A3")
    print("Saved outputs/tables/Table_A3.csv and .docx")
