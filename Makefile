ROOT := $(shell git rev-parse --show-toplevel)
TEXINPUTS := .:$(ROOT)/02-Architecture:$(ROOT)/02-Architecture/diagrams/rendered:$(ROOT)/02-Architecture/generated:

.PHONY: all diagrams docs report matrices check check-project clean

all: diagrams docs

diagrams:
	python3 02-Architecture/diagrams/scripts/gen-rack-d2.py
	d2 fmt 02-Architecture/diagrams/src/*.d2 02-Architecture/diagrams/src/lib/*.d2
	bash 02-Architecture/diagrams/scripts/render.sh
	cd 02-Architecture/diagrams && uv run python -m topology_scene.cli render --scene physical-floor --formats svg,pdf,png --target a3
	cd 02-Architecture/diagrams && uv run python -m topology_scene.cli render --scene logical --formats svg,pdf,png --target a3
	cd 02-Architecture/diagrams && uv run python -m topology_scene.cli render --scene inter-campus --formats svg,pdf,png --target a3

docs: diagrams
	python3 02-Architecture/diagrams/scripts/gen-rack-tables.py
	cd 00-Project && TEXINPUTS="$(TEXINPUTS)" latexmk -lualatex -interaction=nonstopmode -halt-on-error scope.tex naming-conventions.tex
	cd 01-Requirements && TEXINPUTS="$(TEXINPUTS)" latexmk -lualatex -interaction=nonstopmode -halt-on-error project-requirements.tex
	cd 02-Architecture && TEXINPUTS="$(TEXINPUTS)" latexmk -lualatex -interaction=nonstopmode -halt-on-error network-architecture.tex logical-topology.tex physical-topology.tex logical-topology-a3.tex physical-floor-a3.tex inter-campus-a3.tex
	cd 03-Addressing && TEXINPUTS="$(TEXINPUTS)" latexmk -lualatex -interaction=nonstopmode -halt-on-error addressing.tex
	cd 04-Implementation && TEXINPUTS="$(TEXINPUTS)" latexmk -lualatex -interaction=nonstopmode -halt-on-error playbook.tex inter-campus.tex
	cd 06-Troubleshooting && TEXINPUTS="$(TEXINPUTS)" latexmk -lualatex -interaction=nonstopmode -halt-on-error faults.tex
	$(MAKE) report

report:
	bash tools/build-tex.sh 07-Documentation/final-report.tex

matrices:
	uv run --with openpyxl==3.1.5 python tools/build_matrices.py --all

check:
	bash 02-Architecture/diagrams/scripts/check.sh

check-project:
	uv run --with openpyxl==3.1.5 python tools/check_project.py --all

clean:
	for doc in \
		00-Project/scope.tex 00-Project/naming-conventions.tex \
		01-Requirements/project-requirements.tex \
		02-Architecture/network-architecture.tex 02-Architecture/logical-topology.tex \
		02-Architecture/physical-topology.tex 02-Architecture/logical-topology-a3.tex \
		02-Architecture/physical-floor-a3.tex 02-Architecture/inter-campus-a3.tex \
		03-Addressing/addressing.tex 04-Implementation/playbook.tex \
		04-Implementation/inter-campus.tex 06-Troubleshooting/faults.tex \
		07-Documentation/final-report.tex; do \
		(cd "$$(dirname "$$doc")" && latexmk -c "$$(basename "$$doc")") 2>/dev/null || true; \
	done
