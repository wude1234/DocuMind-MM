#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${ENV_NAME:-documind_mm}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

CONDA_PREFIX_PATH="$(conda run -n "$ENV_NAME" python -c 'import sys; print(sys.prefix)')"
export LD_LIBRARY_PATH="$CONDA_PREFIX_PATH/lib:${LD_LIBRARY_PATH:-}"

export EMBEDDING_PROVIDER="${EMBEDDING_PROVIDER:-hf}"
export EMBEDDING_MODEL_NAME="${EMBEDDING_MODEL_NAME:-/home/zrr/models/Qwen3-Embedding-0.6B}"
export EMBEDDING_POOLING="${EMBEDDING_POOLING:-last}"
export EMBEDDING_MAX_LENGTH="${EMBEDDING_MAX_LENGTH:-8192}"
export EMBEDDING_USE_FP16="${EMBEDDING_USE_FP16:-1}"
export EMBEDDING_DEVICES="${EMBEDDING_DEVICES:-cuda:0}"

conda run -n "$ENV_NAME" python scripts/smoke_qwen3_embedding.py
