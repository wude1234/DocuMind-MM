#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${ENV_NAME:-documind_mm}"
CONDA_PREFIX_PATH="$(conda run -n "$ENV_NAME" python -c 'import sys; print(sys.prefix)')"
export LD_LIBRARY_PATH="$CONDA_PREFIX_PATH/lib:${LD_LIBRARY_PATH:-}"

export EMBEDDING_BACKEND="${EMBEDDING_BACKEND:-bge}"
export EMBEDDING_PROVIDER="${EMBEDDING_PROVIDER:-hf}"
export EMBEDDING_MODEL_NAME="${EMBEDDING_MODEL_NAME:-BAAI/bge-small-zh-v1.5}"
export EMBEDDING_USE_FP16="${EMBEDDING_USE_FP16:-0}"
export EMBEDDING_DEVICES="${EMBEDDING_DEVICES:-cpu}"
export COLLECTION_NAME="${COLLECTION_NAME:-documind_text_bge}"

conda run -n "$ENV_NAME" python scripts/smoke_bge.py
