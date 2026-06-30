# DocuMind-MM V3 Evaluation Results

retrieval_recall_at_k uses evidence_page_hit from evaluate_rag.py. bbox_iou is reserved until eval cases include ground-truth and predicted bbox columns.

| Mode | Cases | Recall@k | Answer Hit | Evidence Text Hit | Evidence Page Hit | Visual Recall@k | Citation Hit | LLM Gen | VLM Gen | Avg Latency(s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| hybrid+ollama_vl167_cpu18g | 167 | 0.9521 | 0.9820 | 0.9760 | 0.9521 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | 14.3352 |

## Notes

- `Recall@k` is page-level recall over the retrieved/evidence pages available in the current CSV schema.
- `Visual Recall@k` uses visual page candidates when `mode=hybrid` or `mode=multi-hybrid` returns them.
- `LLM Gen` counts rows whose backend reason shows real Ollama text or vision generation.
- `VLM Gen` counts rows whose backend reason is `generated_from_page_images`.
- `bbox_iou` is intentionally left null until the evaluation set carries bbox labels and predictions.
