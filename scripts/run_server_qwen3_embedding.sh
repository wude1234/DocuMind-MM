#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export EMBEDDING_BACKEND="${EMBEDDING_BACKEND:-bge}"
export EMBEDDING_PROVIDER="${EMBEDDING_PROVIDER:-hf}"
export EMBEDDING_MODEL_NAME="${EMBEDDING_MODEL_NAME:-/home/zrr/models/Qwen3-Embedding-0.6B}"
export EMBEDDING_POOLING="${EMBEDDING_POOLING:-last}"
export EMBEDDING_MAX_LENGTH="${EMBEDDING_MAX_LENGTH:-8192}"
export EMBEDDING_DEVICES="${EMBEDDING_DEVICES:-cuda:0}"
export EMBEDDING_USE_FP16="${EMBEDDING_USE_FP16:-1}"
export COLLECTION_NAME="${COLLECTION_NAME:-documind_text_qwen3}"

exec scripts/run_server_conda.sh
