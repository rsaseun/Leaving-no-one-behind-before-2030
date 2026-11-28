"""Compare every number quoted in the manuscript with a fresh (or cached) run.

python scripts/verify_manuscript_numbers.py [--use-cache]
Writes outputs/results/manuscript_check.csv and exits with status 1 if any number differs.
"""
import argparse
import sys

from _bootstrap import run_and_cache, load_results, OUT_DIR  # noqa: F401
from sdg3_social_policy.manuscript import check_against_manuscript

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--use-cache", action="store_true", help="reuse outputs/cache/results.pkl")
    a = ap.parse_args()
    R = load_results() if a.use_cache else run_and_cache()
    chk = check_against_manuscript(R)
    out = OUT_DIR / "results" / "manuscript_check.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    chk.to_csv(out, index=False)
    for _, r in chk.iterrows():
        print(f"{'OK  ' if r.match else 'FAIL'} {r.description}: manuscript {r.manuscript}, reproduced {r.reproduced}")
    n_fail = int((~chk.match).sum())
    print(f"\n{len(chk) - n_fail} of {len(chk)} manuscript numbers reproduced. Report: {out}")
    sys.exit(1 if n_fail else 0)
