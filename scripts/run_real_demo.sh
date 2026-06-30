#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

# Stable real-demo profile:
# - MinerU parser
# - BGE or Qwen3 text embedding
# - remote Byaldi/ColQwen visual retrieval
# - lexical or Qwen3 reranker
# - optional Ollama VLM page-image answering
#
# Start the visual sidecar first, for example:
#   VISUAL_INDEX_MODEL_NAME=/home/zrr/models/colqwen2-v1.0-local \
#   VISUAL_INDEX_ROOT=$PWD/indexes/byaldi_remote \
#   BYALDI_PORT=8011 scripts/run_byaldi_sidecar_local.sh

export PARSER_BACKEND="${PARSER_BACKEND:-mineru}"
export EMBEDDING_BACKEND="${EMBEDDING_BACKEND:-bge}"
export EMBEDDING_PROVIDER="${EMBEDDING_PROVIDER:-hf}"
export EMBEDDING_MODEL_NAME="${EMBEDDING_MODEL_NAME:-/home/zrr/models/bge-small-zh-v1.5}"
export EMBEDDING_DEVICES="${EMBEDDING_DEVICES:-cuda:0}"
export EMBEDDING_USE_FP16="${EMBEDDING_USE_FP16:-1}"

if [[ "${EMBEDDING_MODEL_NAME,,}" == *qwen3* ]]; then
  export EMBEDDING_POOLING="${EMBEDDING_POOLING:-last}"
  export COLLECTION_NAME="${COLLECTION_NAME:-documind_text_qwen3_remote_demo}"
else
  export COLLECTION_NAME="${COLLECTION_NAME:-documind_text_bge_remote_demo}"
fi

export TRANSFORMERS_OFFLINE="${TRANSFORMERS_OFFLINE:-1}"
export HF_HUB_OFFLINE="${HF_HUB_OFFLINE:-1}"
export VISUAL_INDEX_BACKEND="${VISUAL_INDEX_BACKEND:-remote}"
export VISUAL_INDEX_URL="${VISUAL_INDEX_URL:-http://127.0.0.1:8011}"
export HYBRID_TEXT_WEIGHT="${HYBRID_TEXT_WEIGHT:-0.65}"
export HYBRID_VISUAL_WEIGHT="${HYBRID_VISUAL_WEIGHT:-0.35}"
export HYBRID_VISUAL_PAGE_BLOCK_LIMIT="${HYBRID_VISUAL_PAGE_BLOCK_LIMIT:-6}"

export RERANKER_BACKEND="${RERANKER_BACKEND:-lexical}"
export RERANKER_MODEL_NAME="${RERANKER_MODEL_NAME:-/home/zrr/models/Qwen3-Reranker-0.6B}"
export RERANKER_DEVICES="${RERANKER_DEVICES:-cuda:0}"
export RERANKER_USE_FP16="${RERANKER_USE_FP16:-1}"
export RERANKER_CANDIDATE_K="${RERANKER_CANDIDATE_K:-12}"
export RERANKER_KEEP_K="${RERANKER_KEEP_K:-8}"

export ENABLE_VLM_ANSWER="${ENABLE_VLM_ANSWER:-0}"
export OLLAMA_CHAT_MODEL="${OLLAMA_CHAT_MODEL:-qwen2.5:7b}"
export OLLAMA_VLM_MODEL="${OLLAMA_VLM_MODEL:-qwen2.5vl:7b}"
export OLLAMA_TIMEOUT_SEC="${OLLAMA_TIMEOUT_SEC:-120}"
export OLLAMA_VLM_TIMEOUT_SEC="${OLLAMA_VLM_TIMEOUT_SEC:-45}"

exec scripts/run_server_conda.sh
