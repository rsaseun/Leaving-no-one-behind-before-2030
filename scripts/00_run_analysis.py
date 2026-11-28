"""Step 0: run the full analysis and cache the results (outputs/results/*.csv|json, outputs/cache/results.pkl)."""
from _bootstrap import run_and_cache

if __name__ == "__main__":
    R = run_and_cache()
    print("Analysis complete. Headline numbers written to outputs/results/headline.json")
