#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export BYALDI_ENV_NAME="${BYALDI_ENV_NAME:-documind_byaldi}"
export VISUAL_INDEX_MODEL_NAME="${VISUAL_INDEX_MODEL_NAME:-/home/zrr/models/colqwen2-v1.0-local}"
export VISUAL_INDEX_ROOT="${VISUAL_INDEX_ROOT:-$ROOT_DIR/indexes/byaldi_remote}"

exec scripts/run_byaldi_server_conda.sh
