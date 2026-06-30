#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${ENV_NAME:-documind_mm}"
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"
if [[ -n "${CONDA_PREFIX:-}" && "$(basename "$CONDA_PREFIX")" == "$ENV_NAME" ]]; then
  CONDA_PREFIX_PATH="$CONDA_PREFIX"
else
  CONDA_PREFIX_PATH="$(conda run -n "$ENV_NAME" python -c 'import sys; print(sys.prefix)')"
fi
export LD_LIBRARY_PATH="$CONDA_PREFIX_PATH/lib:${LD_LIBRARY_PATH:-}"

export UPLOAD_DIR="${UPLOAD_DIR:-$ROOT_DIR/data/raw_docs}"
export BLOCKS_DIR="${BLOCKS_DIR:-$ROOT_DIR/data/blocks}"
export PAGE_IMAGES_DIR="${PAGE_IMAGES_DIR:-$ROOT_DIR/data/page_images}"
export CHROMA_DIR="${CHROMA_DIR:-$ROOT_DIR/indexes/chroma}"
export VISUALIZATIONS_DIR="${VISUALIZATIONS_DIR:-$ROOT_DIR/outputs/visualizations}"
export RENDER_PAGE_IMAGES="${RENDER_PAGE_IMAGES:-1}"

export PARSER_BACKEND="${PARSER_BACKEND:-mineru}"
export MINERU_BACKEND="${MINERU_BACKEND:-pipeline}"
export MINERU_MODEL_SOURCE="${MINERU_MODEL_SOURCE:-local}"
if [[ -z "${MINERU_EXECUTABLE:-}" ]]; then
  CONDA_MINERU="$CONDA_PREFIX_PATH/bin/mineru"
  if [[ -x "$CONDA_MINERU" ]]; then
    export MINERU_EXECUTABLE="$CONDA_MINERU"
  else
    echo "MinerU is not installed in conda env '$ENV_NAME'." >&2
    echo "Install it with: conda run -n $ENV_NAME python -m pip install -U 'mineru[all]'" >&2
    exit 1
  fi
fi

export EMBEDDING_BACKEND="${EMBEDDING_BACKEND:-bge}"
export EMBEDDING_PROVIDER="${EMBEDDING_PROVIDER:-hf}"
export EMBEDDING_MODEL_NAME="${EMBEDDING_MODEL_NAME:-BAAI/bge-small-zh-v1.5}"
export EMBEDDING_POOLING="${EMBEDDING_POOLING:-cls}"
export EMBEDDING_MAX_LENGTH="${EMBEDDING_MAX_LENGTH:-512}"
export EMBEDDING_USE_FP16="${EMBEDDING_USE_FP16:-0}"
export EMBEDDING_DEVICES="${EMBEDDING_DEVICES:-cpu}"
export COLLECTION_NAME="${COLLECTION_NAME:-documind_text_bge}"
export RERANKER_BACKEND="${RERANKER_BACKEND:-none}"
export RERANKER_MODEL_NAME="${RERANKER_MODEL_NAME:-Qwen/Qwen3-Reranker-0.6B}"
export RERANKER_CANDIDATE_K="${RERANKER_CANDIDATE_K:-12}"
export RERANKER_KEEP_K="${RERANKER_KEEP_K:-0}"
export VISUAL_INDEX_BACKEND="${VISUAL_INDEX_BACKEND:-mock}"
export VISUAL_INDEX_URL="${VISUAL_INDEX_URL:-http://127.0.0.1:8011}"
export ENABLE_VLM_ANSWER="${ENABLE_VLM_ANSWER:-0}"
export OLLAMA_TIMEOUT_SEC="${OLLAMA_TIMEOUT_SEC:-120}"
export OLLAMA_VLM_TIMEOUT_SEC="${OLLAMA_VLM_TIMEOUT_SEC:-45}"
export HYBRID_TEXT_WEIGHT="${HYBRID_TEXT_WEIGHT:-0.65}"
export HYBRID_VISUAL_WEIGHT="${HYBRID_VISUAL_WEIGHT:-0.35}"

conda run --no-capture-output -n "$ENV_NAME" uvicorn api:app --host 0.0.0.0 --port 8001 --reload
