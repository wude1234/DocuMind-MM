#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export RERANKER_BACKEND="${RERANKER_BACKEND:-qwen3}"
export RERANKER_MODEL_NAME="${RERANKER_MODEL_NAME:-/home/zrr/models/Qwen3-Reranker-0.6B}"
export RERANKER_DEVICES="${RERANKER_DEVICES:-cuda:0}"
export RERANKER_USE_FP16="${RERANKER_USE_FP16:-1}"
export RERANKER_CANDIDATE_K="${RERANKER_CANDIDATE_K:-12}"
export RERANKER_KEEP_K="${RERANKER_KEEP_K:-8}"
export RERANKER_MAX_LENGTH="${RERANKER_MAX_LENGTH:-8192}"

exec scripts/run_server_remote_byaldi.sh
