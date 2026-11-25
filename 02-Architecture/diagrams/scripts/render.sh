#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/src"
OUT="$ROOT/rendered"
mkdir -p "$OUT"

render() {
  local name="$1"
  shift
  local svg="$OUT/$name.svg"
  local pdf="$OUT/$name.pdf"
  local png="$OUT/$name.png"

  d2 "$@" --theme=0 "$SRC/$name.d2" "$svg"
  rsvg-convert -f pdf -o "$pdf" "$svg"
  rsvg-convert -f png -w 2480 -o "$png" "$svg"
  echo "rendered $name (svg, pdf, png)"
}

render rack-mdf --layout=tala --pad=30
render rack-idf-shared --layout=tala --pad=30
render rack-faculty --layout=tala --pad=30
