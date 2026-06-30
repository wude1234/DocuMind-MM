from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path


def main() -> None:
    args = parse_args()
    rows = load_rows(args.inputs)
    summary = summarize(rows)
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize DocuMind-MM evaluation CSV files.")
    parser.add_argument("inputs", nargs="+")
    parser.add_argument("--output", default="outputs/evaluation/summary.json")
    return parser.parse_args()


def load_rows(paths: list[str]) -> list[dict]:
    rows: list[dict] = []
    for path in paths:
        with Path(path).open("r", encoding="utf-8", newline="") as handle:
            for row in csv.DictReader(handle):
                row["source"] = path
                rows.append(row)
    return rows


def summarize(rows: list[dict]) -> dict:
    grouped: dict[str, list[dict]] = {}
    for row in rows:
        key = f"{Path(row['source']).name}:{row['mode']}"
        grouped.setdefault(key, []).append(row)

    return {
        key: {
            "cases": len(items),
            "expected_hit": average(items, "expected_hit"),
            "answer_hit": average(items, "answer_hit"),
            "evidence_text_hit": average(items, "evidence_text_hit"),
            "evidence_page_hit": average(items, "evidence_page_hit"),
            "visual_page_hit": average(items, "visual_page_hit"),
            "avg_latency_sec": average(items, "latency_sec"),
            "avg_retrieved_count": average(items, "retrieved_count"),
            "avg_visual_page_blocks": average(items, "visual_page_blocks"),
            "answer_numeric_check": average(items, "answer_numeric_check"),
            "answer_rewritten": average(items, "answer_rewritten"),
            "answer_term_check": average(items, "answer_term_check"),
            "answer_term_rewritten": average(items, "answer_term_rewritten"),
        }
        for key, items in grouped.items()
    }


def average(rows: list[dict], field: str) -> float:
    values = [float(row.get(field) or 0) for row in rows]
    if not values:
        return 0.0
    return round(sum(values) / len(values), 4)


if __name__ == "__main__":
    main()
