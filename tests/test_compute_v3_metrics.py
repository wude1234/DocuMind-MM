from __future__ import annotations

import pytest

from scripts.compute_v3_metrics import load_rows, render_markdown, summarize


def test_compute_v3_metrics_summarizes_eval_csv_rows() -> None:
    rows = [
        {
            "source": "eval.csv",
            "mode": "text-rag",
            "answer_hit": "1",
            "evidence_text_hit": "1",
            "evidence_page_hit": "0",
            "visual_page_hit": "0",
            "expected_hit": "1",
            "latency_sec": "1.5",
            "api_latency_sec": "1.2",
            "retrieved_count": "4",
            "retrieved_page_count": "0",
            "visual_page_blocks": "0",
            "answer_numeric_check": "1",
            "answer_rewritten": "0",
            "answer": "简洁答案：[doc=demo][page=1]",
        },
        {
            "source": "eval.csv",
            "mode": "text-rag",
            "answer_hit": "0",
            "evidence_text_hit": "1",
            "evidence_page_hit": "1",
            "visual_page_hit": "0",
            "expected_hit": "1",
            "latency_sec": "2.5",
            "api_latency_sec": "2.0",
            "retrieved_count": "6",
            "retrieved_page_count": "0",
            "visual_page_blocks": "0",
            "answer_numeric_check": "0",
            "answer_rewritten": "1",
            "answer": "no citation",
        },
    ]

    summary = summarize(rows)

    metrics = summary["modes"]["text-rag"]
    assert metrics["cases"] == 2
    assert metrics["answer_hit"] == 0.5
    assert metrics["evidence_text_hit"] == 1.0
    assert metrics["retrieval_recall_at_k"] == 0.5
    assert metrics["citation_hit"] == 0.5
    assert metrics["avg_latency_sec"] == 2.0

    markdown = render_markdown(summary)
    assert "DocuMind-MM V3 Evaluation Results" in markdown
    assert "| text-rag | 2 |" in markdown


def test_compute_v3_metrics_rejects_non_eval_csv(tmp_path) -> None:
    path = tmp_path / "cases.jsonl"
    path.write_text('{"doc_id":"demo","question":"q"}\n', encoding="utf-8")

    with pytest.raises(ValueError, match="missing 'mode' column"):
        load_rows([str(path)])
