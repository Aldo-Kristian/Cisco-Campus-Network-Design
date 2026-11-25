#!/usr/bin/env bash
set -euo pipefail

export PATH="$HOME/.proto/shims:$HOME/.local/bin:$PATH"

if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

uv --version

if [ -f 02-Architecture/diagrams/pyproject.toml ]; then
  (cd 02-Architecture/diagrams && uv sync)
fi
