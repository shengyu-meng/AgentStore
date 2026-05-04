#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_DIR="${REDO_REFLECTION_REPO:-$(cd "$SCRIPT_DIR/.." && pwd)}"
PROFILE="${REDO_REFLECTION_PROFILE:-default}"
OUT_DIR="${REDO_REFLECTION_OUTPUT_DIR:-$REPO_DIR/outputs}"

cd "$REPO_DIR"
export PYTHONPATH="$REPO_DIR/src:${PYTHONPATH:-}"
python3 -m redo_reflection.cli run --source hermes --profile "$PROFILE" --days "${REDO_REFLECTION_DAYS:-1}" --output-dir "$OUT_DIR"
