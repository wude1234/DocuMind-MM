from __future__ import annotations

from scripts.generate_eval_questions import build_questions_for_doc
from src.schema import DocumentSummaryCard, RetrievedBlock


class FakeIndex:
    def get_doc_blocks(self, doc_id, limit=None):
        return [
            RetrievedBlock(
                doc_id=doc_id,
                page_id=1,
                block_id="title",
                text="Demo Paper Title",
            ),
            RetrievedBlock(
                doc_id=doc_id,
                page_id=2,
                block_id="table",
                text="<table><tr><td>Method</td><td>GenEval</td></tr><tr><td>SDXL</td><td>0.1</td></tr><tr><td>TokeBi</td><td>0.3</td></tr></table>",
            ),
            RetrievedBlock(
                doc_id=doc_id,
                page_id=3,
                block_id="fig",
                text="Figure 1. Demo figure caption.",
            ),
            RetrievedBlock(
                doc_id=doc_id,
                page_id=4,
                block_id="method",
                text="TokeBi comprises two core components: Causality-Aware Projection Out (CAPO) and Adaptive Token Mixing (ATM).",
            ),
            RetrievedBlock(
                doc_id=doc_id,
                page_id=5,
                block_id="metrics",
                text="Evaluation Metric Details include BLIP-VQA, VQAScore, and VIEScore.",
            ),
        ][:limit]


class FakeService:
    text_index = FakeIndex()

    def get_summary_card(self, doc_id):
        return DocumentSummaryCard(doc_id=doc_id, title="Demo Paper Title")


def test_build_questions_for_doc_uses_title_table_and_figure() -> None:
    questions = build_questions_for_doc(service=FakeService(), doc_id="demo", title="Demo Paper Title")

    question_ids = {item.question_id for item in questions}
    assert "demo_title" in question_ids
    assert "demo_method" in question_ids
    assert "demo_method_components" in question_ids
    assert "demo_datasets" in question_ids
    assert "demo_limitations" in question_ids
    assert "demo_table_1" in question_ids
    assert "demo_table_1_describe" in question_ids
    assert "demo_table_1_compare_TokeBi_vs_SDXL" in question_ids
    assert "demo_figure_1" in question_ids
    assert "demo_capo" in question_ids
    assert "demo_atm" in question_ids
    assert "demo_metrics_detail" in question_ids
