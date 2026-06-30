#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export BYALDI_ENV_NAME="${BYALDI_ENV_NAME:-documind_byaldi}"
export VISUAL_INDEX_MODEL_NAME="${VISUAL_INDEX_MODEL_NAME:-/home/zrr/models/colqwen2.5-v0.2-local}"
export VISUAL_INDEX_ROOT="${VISUAL_INDEX_ROOT:-$ROOT_DIR/indexes/byaldi_colqwen25}"
export BYALDI_PORT="${BYALDI_PORT:-8012}"

conda run --no-capture-output -n "$BYALDI_ENV_NAME" \
  uvicorn scripts.byaldi_server:app --host 127.0.0.1 --port "$BYALDI_PORT"
