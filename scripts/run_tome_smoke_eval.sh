#!/usr/bin/env bash
set -euo pipefail

cd /home/zrr/study/work2/DocuMind-MM

OUT="outputs/evaluation/tome_smoke_latest.csv"
SUMMARY="outputs/evaluation/tome_smoke_latest_summary.json"

conda run --no-capture-output -n documind_mm python scripts/evaluate_rag.py \
  --cases eval_cases.tome.smoke.jsonl \
  --modes hybrid \
  --top-k 5 \
  --request-timeout 20 \
  --output "$OUT"

conda run --no-capture-output -n documind_mm python scripts/summarize_eval.py "$OUT" \
  --output "$SUMMARY"
