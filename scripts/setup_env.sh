#!/usr/bin/env bash
# setup_env.sh — (re)construit l'environnement Python data du vault.
set -euo pipefail
cd "$(dirname "$0")/.."
export PATH="/opt/homebrew/bin:$PATH"
command -v uv >/dev/null || brew install uv
uv venv .venv --python 3.11
uv pip install --python .venv/bin/python \
  pandas polars duckdb openpyxl xlsxwriter matplotlib plotly requests tabulate pyarrow
echo "Environnement pret : .venv/bin/python"
