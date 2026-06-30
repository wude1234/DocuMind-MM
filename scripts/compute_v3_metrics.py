from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from statistics import mean


def main() -> None:
    args = parse_args()
    rows = load_rows(args.inputs)
    summary = summarize(rows)
    output_json = Path(args.output_json)
    output_md = Path(args.output_md)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    output_md.write_text(render_markdown(summary), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build V3-style metrics tables from scripts/evaluate_rag.py CSV output."
    )
    parser.add_argument("inputs", nargs="+", help="Evaluation CSV files produced by scripts/evaluate_rag.py")
    parser.add_argument("--output-json", default="outputs/evaluation/v3_metrics.json")
    parser.add_argument("--output-md", default="outputs/evaluation/v3_results.md")
    return parser.parse_args()


def load_rows(paths: list[str]) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for path in paths:
        with Path(path).open("r", encoding="utf-8", newline="") as handle:
            reader = csv.DictReader(handle)
            if not reader.fieldnames or "mode" not in reader.fieldnames:
                raise ValueError(
                    f"{path} does not look like evaluate_rag.py CSV output; missing 'mode' column."
                )
            for row in reader:
                row["source"] = path
                rows.append(row)
    return rows


def summarize(rows: list[dict[str, str]]) -> dict:
    grouped: dict[str, list[dict[str, str]]] = {}
    for row in rows:
        grouped.setdefault(row.get("mode") or "unknown", []).append(row)

    modes = {}
    for mode, items in sorted(grouped.items()):
        modes[mode] = {
            "cases": len(items),
            "answer_hit": avg_bool(items, "answer_hit"),
            "evidence_text_hit": avg_bool(items, "evidence_text_hit"),
            "evidence_page_hit": avg_bool(items, "evidence_page_hit"),
            "retrieval_recall_at_k": avg_bool(items, "evidence_page_hit"),
            "visual_recall_at_k": avg_bool(items, "visual_page_hit"),
            "expected_hit": avg_bool(items, "expected_hit"),
            "citation_hit": avg_citation(items),
            "llm_generation_rate": avg_backend_reason(
                items,
                {"generated_from_context", "generated_from_page_images"},
            ),
            "text_generation_rate": avg_backend_reason(items, {"generated_from_context"}),
            "vlm_generation_rate": avg_backend_reason(items, {"generated_from_page_images"}),
            "avg_latency_sec": avg_float(items, "latency_sec"),
            "avg_api_latency_sec": avg_float(items, "api_latency_sec"),
            "avg_retrieved_blocks": avg_float(items, "retrieved_count"),
            "avg_retrieved_pages": avg_float(items, "retrieved_page_count"),
            "avg_visual_page_blocks": avg_float(items, "visual_page_blocks"),
            "numeric_guard_rate": avg_bool(items, "answer_numeric_check"),
            "answer_rewrite_rate": avg_bool(items, "answer_rewritten"),
            "bbox_iou": None,
        }

    return {
        "schema": "documind-mm.v3.metrics",
        "inputs": sorted({row["source"] for row in rows}),
        "total_rows": len(rows),
        "metrics_note": (
            "retrieval_recall_at_k uses evidence_page_hit from evaluate_rag.py. "
            "bbox_iou is reserved until eval cases include ground-truth and predicted bbox columns."
        ),
        "modes": modes,
    }


def avg_bool(rows: list[dict[str, str]], field: str) -> float:
    if not rows:
        return 0.0
    return round(sum(1 for row in rows if truthy(row.get(field))) / len(rows), 4)


def avg_citation(rows: list[dict[str, str]]) -> float:
    if not rows:
        return 0.0
    hits = 0
    for row in rows:
        answer = row.get("answer", "")
        if "[doc=" in answer and "[page=" in answer:
            hits += 1
    return round(hits / len(rows), 4)


def avg_backend_reason(rows: list[dict[str, str]], reasons: set[str]) -> float:
    if not rows:
        return 0.0
    hits = sum(1 for row in rows if (row.get("backend_reason") or "").strip() in reasons)
    return round(hits / len(rows), 4)


def avg_float(rows: list[dict[str, str]], field: str) -> float:
    values = [to_float(row.get(field)) for row in rows if row.get(field) not in {None, ""}]
    return round(mean(values), 4) if values else 0.0


def truthy(value: str | None) -> bool:
    return str(value or "").strip().lower() in {"1", "true", "yes", "y"}


def to_float(value: str | None) -> float:
    try:
        return float(value or 0)
    except ValueError:
        return 0.0


def render_markdown(summary: dict) -> str:
    lines = [
        "# DocuMind-MM V3 Evaluation Results",
        "",
        summary["metrics_note"],
        "",
        "| Mode | Cases | Recall@k | Answer Hit | Evidence Text Hit | Evidence Page Hit | Visual Recall@k | Citation Hit | LLM Gen | VLM Gen | Avg Latency(s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for mode, metrics in summary["modes"].items():
        lines.append(
            "| {mode} | {cases} | {recall:.4f} | {answer:.4f} | {evidence_text:.4f} | "
            "{evidence_page:.4f} | {visual:.4f} | {citation:.4f} | {llm_gen:.4f} | "
            "{vlm_gen:.4f} | {latency:.4f} |".format(
                mode=mode,
                cases=metrics["cases"],
                recall=metrics["retrieval_recall_at_k"],
                answer=metrics["answer_hit"],
                evidence_text=metrics["evidence_text_hit"],
                evidence_page=metrics["evidence_page_hit"],
                visual=metrics["visual_recall_at_k"],
                citation=metrics["citation_hit"],
                llm_gen=metrics["llm_generation_rate"],
                vlm_gen=metrics["vlm_generation_rate"],
                latency=metrics["avg_latency_sec"],
            )
        )
    lines.extend([
        "",
        "## Notes",
        "",
        "- `Recall@k` is page-level recall over the retrieved/evidence pages available in the current CSV schema.",
        "- `Visual Recall@k` uses visual page candidates when `mode=hybrid` or `mode=multi-hybrid` returns them.",
        "- `LLM Gen` counts rows whose backend reason shows real Ollama text or vision generation.",
        "- `VLM Gen` counts rows whose backend reason is `generated_from_page_images`.",
        "- `bbox_iou` is intentionally left null until the evaluation set carries bbox labels and predictions.",
    ])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    main()
