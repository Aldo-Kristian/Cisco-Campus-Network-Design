.PHONY: all diagrams docs report check clean

all: diagrams docs

diagrams:
	python3 02-Architecture/diagrams/scripts/gen-rack-d2.py
	d2 fmt 02-Architecture/diagrams/src/*.d2 02-Architecture/diagrams/src/lib/*.d2
	bash 02-Architecture/diagrams/scripts/render.sh
	cd 02-Architecture/diagrams && uv run python -m topology_scene.cli render --scene physical-floor --formats svg,pdf,png --target a3
	cd 02-Architecture/diagrams && uv run python -m topology_scene.cli render --scene logical --formats svg,pdf,png --target a3

docs: diagrams
	python3 02-Architecture/diagrams/scripts/gen-rack-tables.py
	latexmk -cd -lualatex -interaction=nonstopmode -halt-on-error 02-Architecture/logical-topology.tex
	latexmk -cd -lualatex -interaction=nonstopmode -halt-on-error 02-Architecture/physical-topology.tex
	latexmk -cd -lualatex -interaction=nonstopmode -halt-on-error 02-Architecture/logical-topology-a3.tex
	latexmk -cd -lualatex -interaction=nonstopmode -halt-on-error 02-Architecture/physical-floor-a3.tex
	$(MAKE) report

report:
	cd 07-Documentation && TEXINPUTS=".:../02-Architecture:" latexmk -lualatex -interaction=nonstopmode -halt-on-error final-report.tex

check:
	bash 02-Architecture/diagrams/scripts/check.sh

clean:
	latexmk -cd -c 02-Architecture/logical-topology.tex 2>/dev/null || true
	latexmk -cd -c 02-Architecture/physical-topology.tex 2>/dev/null || true
	latexmk -cd -c 02-Architecture/logical-topology-a3.tex 2>/dev/null || true
	latexmk -cd -c 02-Architecture/physical-floor-a3.tex 2>/dev/null || true
	cd 07-Documentation && latexmk -c final-report.tex 2>/dev/null || true
