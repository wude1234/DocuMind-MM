from __future__ import annotations

from src.retriever.table_extractor import TableExtractor
from src.schema import Evidence


def test_table_extractor_answers_highest_metric() -> None:
    evidence = [
        Evidence(
            doc_id="doc",
            page_id=3,
            block_id="table",
            evidence_text=(
                "Table 1\n"
                "<table><tr><td>Method</td><td>GenEval</td></tr>"
                "<tr><td>SDXL</td><td>0.2050</td></tr>"
                "<tr><td>TokeBi</td><td>0.4525</td></tr></table>"
            ),
        )
    ]

    result = TableExtractor().answer_numeric_question("表 1 中 GenEval 最高的是谁？", evidence)

    assert result is not None
    answer, item, values = result
    assert "TokeBi" in answer
    assert "0.4525" in values
    assert item.block_id == "table"


def test_table_extractor_uses_requested_metric_column_for_comparison() -> None:
    evidence = [
        Evidence(
            doc_id="doc",
            page_id=3,
            block_id="table",
            evidence_text=(
                "Table 1\n"
                "<table><tr><td>Method</td><td>GenEval</td><td>VIEScore</td></tr>"
                "<tr><td>SDXL</td><td>0.2050</td><td>7.380</td></tr>"
                "<tr><td>TokeBi</td><td>0.4525</td><td>8.328</td></tr></table>"
            ),
        )
    ]

    result = TableExtractor().answer_numeric_question("TokeBi 相比 SDXL 在 GenEval 上提升多少？", evidence)

    assert result is not None
    answer, _, values = result
    assert "120.7%" in values
    assert "0.4525" in values
    assert "0.2050" in values
    assert "8.328" not in answer


def test_table_extractor_expands_rowspan_cells() -> None:
    text = (
        "<table>"
        "<tr><td>Method</td><td>GenEval</td></tr>"
        "<tr><td rowspan=\"2\">TokeBi</td><td>0.4525</td></tr>"
        "<tr><td>0.5000</td></tr>"
        "</table>"
    )

    table = TableExtractor().parse_tables(text)[0]

    assert table.rows == [
        ["Method", "GenEval"],
        ["TokeBi", "0.4525"],
        ["TokeBi", "0.5000"],
    ]
