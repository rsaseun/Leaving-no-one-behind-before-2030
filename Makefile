# Reproduce the analysis:  make all   (or: python scripts/make_all.py)
PY ?= python

.PHONY: all install analysis figures tables verify test clean

all:            ## analysis, figures, tables and the manuscript check
	$(PY) scripts/make_all.py

install:        ## install pinned dependencies
	$(PY) -m pip install -r requirements.txt

analysis:       ## numerical results only (outputs/results)
	$(PY) scripts/00_run_analysis.py

figures: analysis
	for f in scripts/figures/*.py; do $(PY) $$f || exit 1; done

tables: analysis
	for f in scripts/tables/*.py; do $(PY) $$f || exit 1; done

verify:         ## compare every number quoted in the manuscript with a fresh run
	$(PY) scripts/verify_manuscript_numbers.py

test:           ## unit tests and end-to-end reproduction tests
	$(PY) -m pytest -q

clean:
	rm -rf outputs .pytest_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
