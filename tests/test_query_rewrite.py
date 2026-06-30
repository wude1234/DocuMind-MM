from __future__ import annotations

from src.retriever.query_rewrite import RuleBasedQueryRewriter


def test_query_rewriter_adds_table_and_metric_hints() -> None:
    rewritten = RuleBasedQueryRewriter().rewrite("表 1 中 TokeBi 相比 SDXL 在 GenEval 上提升了多少？")

    assert "English retrieval hints:" in rewritten
    assert "Table 1 table caption rows values" in rewritten
    assert "improvement increase gain compared to" in rewritten
    assert "geneval" in rewritten
    assert "tokebi" in rewritten


def test_query_rewriter_adds_figure_and_geometry_hints() -> None:
    rewritten = RuleBasedQueryRewriter().rewrite("Figure 7 说明 TokeBi 对 token geometry 有什么影响？")

    assert "Figure 7 Fig. 7 figure caption" in rewritten
    assert "token geometry geometrical properties MSE angle norm" in rewritten
    assert "tokebi" in rewritten


def test_query_rewriter_keeps_plain_question_without_hints() -> None:
    question = "这是什么？"

    assert RuleBasedQueryRewriter().rewrite(question) == question
