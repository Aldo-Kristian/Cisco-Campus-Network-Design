#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 1 ]; then
  echo "usage: $0 PATH/TO/DOCUMENT.tex" >&2
  exit 2
fi

ROOT="$(git rev-parse --show-toplevel)"
tex="$1"
cd "$(dirname "$tex")"
TEXINPUTS=".:$ROOT/02-Architecture:$ROOT/02-Architecture/diagrams/rendered:$ROOT/02-Architecture/generated:" \
  latexmk -lualatex -interaction=nonstopmode -halt-on-error "$(basename "$tex")"
