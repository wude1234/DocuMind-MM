#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${BYALDI_ENV_NAME:-documind_byaldi}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export VISUAL_INDEX_MODEL_NAME="${VISUAL_INDEX_MODEL_NAME:-vidore/colqwen2-v1.0}"
export VISUAL_INDEX_ROOT="${VISUAL_INDEX_ROOT:-$ROOT_DIR/indexes/byaldi_remote}"
export BYALDI_DEVICE="${BYALDI_DEVICE:-cuda}"

conda run --no-capture-output -n "$ENV_NAME" uvicorn scripts.byaldi_server:app --host 127.0.0.1 --port 8011
