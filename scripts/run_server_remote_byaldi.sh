#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export EMBEDDING_MODEL_NAME="${EMBEDDING_MODEL_NAME:-/home/zrr/models/bge-small-zh-v1.5}"
export TRANSFORMERS_OFFLINE="${TRANSFORMERS_OFFLINE:-1}"
export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"
export VISUAL_INDEX_BACKEND="${VISUAL_INDEX_BACKEND:-remote}"
export VISUAL_INDEX_URL="${VISUAL_INDEX_URL:-http://127.0.0.1:8011}"
export ENABLE_VLM_ANSWER="${ENABLE_VLM_ANSWER:-0}"
export OLLAMA_VLM_TIMEOUT_SEC="${OLLAMA_VLM_TIMEOUT_SEC:-20}"
export EMBEDDING_DEVICES="${EMBEDDING_DEVICES:-cuda:0}"
export EMBEDDING_USE_FP16="${EMBEDDING_USE_FP16:-1}"
export COLLECTION_NAME="${COLLECTION_NAME:-documind_text_bge_remote}"

exec scripts/run_server_conda.sh
