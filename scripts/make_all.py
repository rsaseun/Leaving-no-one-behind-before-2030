"""Reproduce every number, figure and table and check them against the manuscript.

python scripts/make_all.py [--use-cache]
"""
import argparse
import time

from _bootstrap import run_and_cache, load_results, save_table, FIG_DIR, TAB_DIR
from sdg3_social_policy import figures, tables
from sdg3_social_policy.docx_tables import write_tables_docx
from sdg3_social_policy.manuscript import check_against_manuscript

FIGURES = {
    "Figure_1": "figure_1_social_gradients",
    "Figure_2": "figure_2_fsqca_xy",
    "Figure_3": "figure_3_required_acceleration",
}
TABLES = {
    "Table_1": "table_1_configurations",
    "Table_2": "table_2_policy_portfolio",
    "Table_A1": "table_a1_social_gradients",
    "Table_A2": "table_a2_necessity",
    "Table_A3": "table_a3_truth_tables",
    "Table_A4": "table_a4_policy_gap",
}

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--use-cache", action="store_true", help="reuse outputs/cache/results.pkl instead of re-running the analysis")
    a = ap.parse_args()
    t0 = time.time()
    R = load_results() if a.use_cache else run_and_cache()
    for name, func in FIGURES.items():
        getattr(figures, func)(R, FIG_DIR / name)
        print("figure", name)
    built = []
    for name, func in TABLES.items():
        tb = getattr(tables, func)(R)
        save_table(tb, name)
        built.append(tb)
        print("table", name)
    write_tables_docx(built, TAB_DIR / "All_Tables.docx")
    chk = check_against_manuscript(R)
    chk.to_csv(FIG_DIR.parent / "results" / "manuscript_check.csv", index=False)
    print(f"manuscript check: {int(chk.match.sum())} of {len(chk)} quoted numbers reproduced")
    print(f"Done in {time.time() - t0:.0f} s. Outputs in outputs/")
