.PHONY: all figures diagrams preview clean
PYTHON := $(if $(wildcard .venv/bin/python),.venv/bin/python,python3)
all: poster.pdf

assets/generated/task_horizons.pdf: scripts/make_figures.py data/main_results.csv data/training_times.csv data/feature_widths.csv data/circle_feature_widths.csv data/component_ablations.csv data/grouping_budget.csv
	$(PYTHON) scripts/make_figures.py

assets/generated/feature_widths.pdf assets/generated/extractor_ablation.tex assets/generated/head_ablation.tex assets/generated/grouping_budget.pdf: assets/generated/task_horizons.pdf
	@test -f $@ || $(PYTHON) scripts/make_figures.py

assets/generated/training_times.tex: assets/generated/task_horizons.pdf
	@test -f $@ || $(PYTHON) scripts/make_figures.py

poster.pdf: poster.tex references.tex $(wildcard assets/examples/*.jpg) assets/generated/task_horizons.pdf assets/generated/training_times.tex assets/generated/feature_widths.pdf assets/generated/extractor_ablation.tex assets/generated/head_ablation.tex assets/generated/grouping_budget.pdf assets/generated/extractor.pdf assets/generated/ensembling.pdf
	latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build poster.tex
	cp build/poster.pdf poster.pdf
	mkdir -p output/pdf
	cp build/poster.pdf output/pdf/neurips_poster.pdf

figures:
	$(PYTHON) scripts/make_figures.py

diagrams:
	$(PYTHON) scripts/restyle_diagrams.py
	$(PYTHON) scripts/export_diagrams.py

preview: poster.pdf
	pdftoppm -singlefile -scale-to 3000 -png poster.pdf poster_preview

clean:
	latexmk -C -outdir=build poster.tex
