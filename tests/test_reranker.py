from __future__ import annotations

from src.index.reranker import LexicalReranker, NoopReranker, Qwen3Reranker
from src.schema import RetrievedBlock


def _block(block_id: str, text: str, score: float = 0.0) -> RetrievedBlock:
    return RetrievedBlock(
        doc_id="doc",
        page_id=1,
        block_id=block_id,
        text=text,
        score=score,
    )


def test_noop_reranker_preserves_order() -> None:
    blocks = [_block("a", "alpha"), _block("b", "beta")]

    assert [block.block_id for block in NoopReranker().rerank("question", blocks)] == ["a", "b"]


def test_lexical_reranker_promotes_matching_table_block() -> None:
    blocks = [
        _block("intro", "Unrelated method overview.", score=0.2),
        _block("table", "Table 1 reports GenEval improvement of 120.7%.", score=0.0),
    ]

    reranked = LexicalReranker().rerank("表 1 中 GenEval 提升多少？", blocks)

    assert reranked[0].block_id == "table"
    assert reranked[0].score > blocks[1].score


def test_lexical_reranker_promotes_short_title_block() -> None:
    blocks = [
        _block("body", "This paragraph studies text token embeddings and semantic binding.", score=0.2),
        _block(
            "title",
            "Geometrical Properties of Text Token Embeddings for Strong Semantic Binding in Text-to-Image Generation",
            score=0.1,
        ),
    ]

    reranked = LexicalReranker().rerank("这篇论文的标题是什么？", blocks)

    assert reranked[0].block_id == "title"


def test_qwen3_reranker_formats_pair_prompt() -> None:
    reranker = Qwen3Reranker(model_name="/tmp/local-qwen3-reranker", instruction="Find evidence")

    prompt = reranker._format_pair("问题", "证据")

    assert "Find evidence" in prompt
    assert "Query: 问题" in prompt
    assert "Passage: 证据" in prompt
    assert "Answer:" in prompt
