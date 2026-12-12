PYTHON ?= python
TECTONIC ?= tectonic

all: paper2-review.pdf

figures/figure2-all-pairs.pdf: scripts/build_tables_and_figures.py
	$(PYTHON) scripts/build_tables_and_figures.py

paper2-review.pdf: figures/figure2-all-pairs.pdf main.tex references.bib sections/*.tex
	$(PYTHON) scripts/check_manuscript_numbers.py
	$(TECTONIC) -X compile main.tex --outdir build
	cp build/main.pdf paper2-review.pdf

clean:
	rm -rf build paper2-review.pdf
