from __future__ import annotations

from src.index.visual_index import MockVisualIndex
from src.retriever.hybrid_retriever import HybridRetriever
from src.schema import RetrievedBlock


class PreferTableReranker:
    def rerank(self, question, blocks, top_k=None):
        reranked = sorted(blocks, key=lambda block: "Table 1" in block.text, reverse=True)
        return reranked[:top_k] if top_k else reranked


class DummyTextRetriever:
    def __init__(self) -> None:
        self.last_search_question = None
        self.last_keyword_question = None

    def search(self, question, top_k, doc_id=None, metadata_filter=None):
        self.last_search_question = question
        return [
            RetrievedBlock(
                doc_id="demo",
                page_id=2,
                block_id="b2",
                text="文本证据",
                image_path="/tmp/p2.png",
                score=0.8,
            ),
            RetrievedBlock(
                doc_id="demo",
                page_id=1,
                block_id="b1",
                text="其他文本",
                image_path="/tmp/p1.png",
                score=0.1,
            ),
        ][:top_k]

    def keyword_search(self, question, top_k, doc_id=None, page_ids=None, metadata_filter=None):
        self.last_keyword_question = question
        if "Table 1" in question:
            return [
                RetrievedBlock(
                    doc_id="demo",
                    page_id=3,
                    block_id="table-1",
                    text="Table 1 shows GenEval improvement.",
                    image_path="/tmp/p3.png",
                    score=0.9,
                )
            ][:top_k]
        return []

    def get_page_blocks(self, doc_id, page_id, limit=5, metadata_filter=None):
        if page_id == 1:
            blocks = [
                RetrievedBlock(
                    doc_id="demo",
                    page_id=1,
                    block_id="title",
                    text="视觉页标题",
                    image_path="/tmp/p1.png",
                    score=0.0,
                )
            ]
            return blocks if limit is None else blocks[:limit]
        if page_id == 3:
            blocks = [
                RetrievedBlock(
                    doc_id="demo",
                    page_id=3,
                    block_id="caption-before",
                    text="The table reports GenEval and binding metrics.",
                    image_path="/tmp/p3.png",
                    score=0.0,
                ),
                RetrievedBlock(
                    doc_id="demo",
                    page_id=3,
                    block_id="table-1",
                    text="Table 1 shows GenEval improvement.",
                    image_path="/tmp/p3.png",
                    score=0.0,
                ),
                RetrievedBlock(
                    doc_id="demo",
                    page_id=3,
                    block_id="table-row",
                    text="TokeBi improves over SDXL by 120.7%.",
                    image_path="/tmp/p3.png",
                    score=0.0,
                ),
            ]
            return blocks if limit is None else blocks[:limit]
        return []


def test_hybrid_retriever_fuses_text_and_visual_pages() -> None:
    visual_index = MockVisualIndex()
    visual_index.add_pages("demo", {1: "/tmp/p1.png", 2: "/tmp/p2.png"})
    retriever = HybridRetriever(
        text_retriever=DummyTextRetriever(),
        visual_index=visual_index,
        text_weight=0.5,
        visual_weight=0.5,
    )

    context = retriever.search("问题", top_k=2, doc_id="demo")

    assert context.candidate_blocks
    assert len(context.candidate_pages) == 2
    assert context.debug_info["visual_topk"] == 2
    assert context.debug_info["text_topk"] == 2
    assert context.debug_info["anchor_topk"] == 0
    assert context.debug_info["visual_page_blocks"] == 1
    assert any(block.block_id == "title" for block in context.candidate_blocks)


def test_hybrid_retriever_includes_anchor_blocks() -> None:
    visual_index = MockVisualIndex()
    visual_index.add_pages("demo", {1: "/tmp/p1.png", 2: "/tmp/p2.png"})
    retriever = HybridRetriever(
        text_retriever=DummyTextRetriever(),
        visual_index=visual_index,
        text_weight=0.5,
        visual_weight=0.5,
    )

    context = retriever.search("Table 1 说明什么？", top_k=2, doc_id="demo")

    assert context.debug_info["anchor_topk"] == 1
    assert context.debug_info["anchor_context_blocks"] == 2
    assert any(block.block_id == "table-1" for block in context.candidate_blocks)
    assert any(block.block_id == "table-row" for block in context.candidate_blocks)


def test_hybrid_retriever_degrades_without_visual_index() -> None:
    retriever = HybridRetriever(text_retriever=DummyTextRetriever(), visual_index=None)

    context = retriever.search("问题", top_k=2, doc_id="demo")

    assert context.candidate_blocks
    assert context.candidate_pages
    assert context.debug_info["visual_available"] is False
    assert context.debug_info["visual_topk"] == 0
    assert context.debug_info["visual_error"] is None


class FailingVisualIndex:
    def search(self, query, top_k, doc_id=None):
        raise RuntimeError("visual backend failed")


def test_hybrid_retriever_reports_visual_errors() -> None:
    retriever = HybridRetriever(text_retriever=DummyTextRetriever(), visual_index=FailingVisualIndex())

    context = retriever.search("问题", top_k=2, doc_id="demo")

    assert context.candidate_blocks
    assert context.debug_info["visual_topk"] == 0
    assert context.debug_info["visual_error"] == "visual backend failed"


def test_hybrid_retriever_can_rerank_candidate_blocks() -> None:
    retriever = HybridRetriever(
        text_retriever=DummyTextRetriever(),
        visual_index=None,
        reranker=PreferTableReranker(),
        reranker_candidate_k=8,
    )

    context = retriever.search("Table 1 说明什么？", top_k=2, doc_id="demo")

    assert context.candidate_blocks[0].block_id == "table-1"
    assert context.debug_info["reranked_blocks"] >= 2


def test_hybrid_retriever_can_rewrite_query_for_retrieval() -> None:
    text_retriever = DummyTextRetriever()
    retriever = HybridRetriever(
        text_retriever=text_retriever,
        visual_index=None,
        query_rewrite_backend="rule",
    )

    context = retriever.search("表 1 中 TokeBi 在 GenEval 上提升了多少？", top_k=2, doc_id="demo")

    assert text_retriever.last_search_question is not None
    assert "English retrieval hints:" in text_retriever.last_search_question
    assert "Table 1 table caption rows values" in text_retriever.last_search_question
    assert "geneval" in text_retriever.last_search_question
    assert context.debug_info["query_rewrite_backend"] == "rule"
    assert context.debug_info["retrieval_question"] == text_retriever.last_search_question
