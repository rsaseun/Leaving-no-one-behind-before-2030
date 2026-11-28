"""Table 1: Configurations sufficient for low under-five mortality and high UHC coverage.

Regenerates outputs/tables/Table_1.csv and .docx from the cached results.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from _bootstrap import load_results, save_table  # noqa: E402
from sdg3_social_policy.tables import table_1_configurations  # noqa: E402

if __name__ == "__main__":
    save_table(table_1_configurations(load_results()), "Table_1")
    print("Saved outputs/tables/Table_1.csv and .docx")
