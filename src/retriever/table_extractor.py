from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
import re

from src.schema import Evidence


@dataclass(frozen=True)
class TableCell:
    text: str


@dataclass(frozen=True)
class TableData:
    rows: list[list[str]]


class _SimpleTableParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.rows: list[list[str]] = []
        self._current_row: list[str] | None = None
        self._current_cell: list[str] | None = None
        self._current_col = 0
        self._current_colspan = 1
        self._current_rowspan = 1
        self._rowspans: dict[int, tuple[int, str]] = {}

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag == "tr":
            self._current_row = []
            self._current_col = 0
        elif tag in {"td", "th"}:
            self._fill_pending_rowspans()
            self._current_cell = []
            attrs_dict = dict(attrs)
            try:
                self._current_colspan = max(1, int(attrs_dict.get("colspan", "1")))
            except ValueError:
                self._current_colspan = 1
            try:
                self._current_rowspan = max(1, int(attrs_dict.get("rowspan", "1")))
            except ValueError:
                self._current_rowspan = 1

    def handle_data(self, data: str) -> None:
        if self._current_cell is not None:
            self._current_cell.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"td", "th"} and self._current_row is not None and self._current_cell is not None:
            text = " ".join("".join(self._current_cell).split())
            for _ in range(self._current_colspan):
                self._current_row.append(text)
                if self._current_rowspan > 1:
                    self._rowspans[self._current_col] = (self._current_rowspan - 1, text)
                self._current_col += 1
            self._current_cell = None
            self._current_colspan = 1
            self._current_rowspan = 1
        elif tag == "tr" and self._current_row is not None:
            self._fill_pending_rowspans()
            if any(cell.strip() for cell in self._current_row):
                self.rows.append(self._current_row)
            self._current_row = None

    def _fill_pending_rowspans(self) -> None:
        if self._current_row is None:
            return
        while self._current_col in self._rowspans:
            remaining, text = self._rowspans[self._current_col]
            self._current_row.append(text)
            if remaining <= 1:
                del self._rowspans[self._current_col]
            else:
                self._rowspans[self._current_col] = (remaining - 1, text)
            self._current_col += 1


class TableExtractor:
    def parse_tables(self, text: str) -> list[TableData]:
        tables: list[TableData] = []
        for match in re.finditer(r"<table\b.*?</table>", text, flags=re.IGNORECASE | re.DOTALL):
            parser = _SimpleTableParser()
            parser.feed(match.group(0))
            if parser.rows:
                tables.append(TableData(rows=parser.rows))
        return tables

    def answer_numeric_question(self, question: str, evidence: list[Evidence]) -> tuple[str, Evidence, list[str]] | None:
        lower_question = question.lower()
        table_evidence = [
            item
            for item in evidence
            if "<table" in item.evidence_text.lower()
        ]
        if not table_evidence:
            return None

        for item in table_evidence:
            for table in self.parse_tables(item.evidence_text):
                result = self._answer_from_table(question=question, lower_question=lower_question, table=table)
                if result is None:
                    continue
                answer, values = result
                cited = self._citation(item)
                return f"{answer}\n依据：{cited}", item, values
        return None

    def _answer_from_table(
        self,
        question: str,
        lower_question: str,
        table: TableData,
    ) -> tuple[str, list[str]] | None:
        if len(table.rows) < 2:
            return None
        flat_rows = [" | ".join(row) for row in table.rows]
        flat_text = "\n".join(flat_rows)

        if self._asks_highest(question, lower_question):
            metric = self._metric_hint(question, lower_question)
            row = self._best_numeric_row(table.rows, metric=metric, reverse=True)
            if row is None:
                return None
            label, value = row
            return f"简洁答案：表格中 {metric or '目标指标'} 最高的是 {label}，数值为 {value}。", [label, value]

        if self._asks_lowest(question, lower_question):
            metric = self._metric_hint(question, lower_question)
            row = self._best_numeric_row(table.rows, metric=metric, reverse=False)
            if row is None:
                return None
            label, value = row
            return f"简洁答案：表格中 {metric or '目标指标'} 最低的是 {label}，数值为 {value}。", [label, value]

        comparison = self._comparison_terms(lower_question)
        if comparison is not None:
            left, right = comparison
            metric = self._metric_hint(question, lower_question)
            numbers = self._row_values_by_label(table.rows, [left, right], metric=metric)
            if left not in numbers or right not in numbers:
                numbers = self._numbers_near_terms(flat_text, [left, right])
            if left in numbers and right in numbers:
                gain = numbers[left] - numbers[right]
                if "提升" in question or "improvement" in lower_question or "相比" in question:
                    if abs(numbers[right]) > 1e-12:
                        percent = gain / numbers[right] * 100.0
                        return (
                            f"简洁答案：{left} 相比 {right} 高 {gain:.4f}，相对提升约 {percent:.1f}%。",
                            [left, right, f"{numbers[left]:.4f}", f"{numbers[right]:.4f}", f"{percent:.1f}%"],
                        )
                    return (
                        f"简洁答案：{left} 相比 {right} 高 {gain:.4f}。",
                        [left, right, f"{numbers[left]:.4f}", f"{numbers[right]:.4f}"],
                    )

        return None

    def _best_numeric_row(
        self,
        rows: list[list[str]],
        metric: str | None,
        reverse: bool,
    ) -> tuple[str, str] | None:
        metric_indexes = self._metric_column_indexes(rows, metric)
        candidates: list[tuple[float, str, str]] = []
        for row in rows[1:]:
            if not row:
                continue
            value = self._select_row_number(row, metric_indexes=metric_indexes)
            if value is None:
                continue
            label = row[0] or "unknown"
            candidates.append((value[0], label, value[1]))
        if not candidates:
            return None
        candidates.sort(key=lambda item: item[0], reverse=reverse)
        _, label, value_text = candidates[0]
        return label, value_text

    def _select_row_number(self, row: list[str], metric_indexes: list[int] | None) -> tuple[float, str] | None:
        cells = [row[index] for index in metric_indexes if index < len(row)] if metric_indexes else row[1:]
        if not cells:
            cells = row[1:] if len(row) > 1 else row
        numeric: list[tuple[float, str]] = []
        for cell in cells:
            for match in re.finditer(r"-?\d+(?:\.\d+)?%?", cell):
                text = match.group(0)
                numeric.append((float(text.rstrip("%")), text))
        if not numeric:
            return None
        return numeric[-1] if metric_indexes else max(numeric, key=lambda item: item[0])

    def _metric_column_indexes(self, rows: list[list[str]], metric: str | None) -> list[int] | None:
        if not metric:
            return None
        aliases = {
            "geneval": ["geneval"],
            "viescore": ["viescore"],
            "vqascore": ["vqascore"],
            "cic": ["cic"],
            "blip-vqa": ["blip-vqa", "blip"],
        }.get(metric.lower(), [metric.lower()])
        indexes: list[int] = []
        for header_row in rows[:2]:
            for index, cell in enumerate(header_row):
                lower = cell.lower()
                if any(alias in lower for alias in aliases):
                    indexes.append(index)
            if indexes:
                return indexes
        return None

    def _row_values_by_label(
        self,
        rows: list[list[str]],
        labels: list[str],
        metric: str | None,
    ) -> dict[str, float]:
        metric_indexes = self._metric_column_indexes(rows, metric)
        values: dict[str, float] = {}
        for row in rows[1:]:
            if not row:
                continue
            row_label = row[0].lower()
            for label in labels:
                if label.lower() not in row_label:
                    continue
                selected = self._select_row_number(row, metric_indexes=metric_indexes)
                if selected is not None:
                    values[label] = selected[0]
        return values

    def _numbers_near_terms(self, text: str, terms: list[str]) -> dict[str, float]:
        lower = text.lower()
        values: dict[str, float] = {}
        for term in terms:
            index = lower.find(term.lower())
            if index < 0:
                continue
            window = text[index : index + 360]
            numbers = [
                float(match.group(0).rstrip("%"))
                for match in re.finditer(r"-?\d+(?:\.\d+)?%?", window)
            ]
            if numbers:
                values[term] = numbers[-1]
        return values

    def _comparison_terms(self, lower_question: str) -> tuple[str, str] | None:
        known_terms = ["tokebi", "sdxl", "tome", "magnet", "syngen", "structurediff"]
        found = [term for term in known_terms if term in lower_question]
        if len(found) >= 2:
            return found[0], found[1]
        return None

    def _metric_hint(self, question: str, lower_question: str) -> str | None:
        known_metrics = ["geneval", "viescore", "vqascore", "cic", "blip-vqa"]
        for metric in known_metrics:
            if metric in lower_question:
                return metric
        if "指标" in question:
            return "metric"
        return None

    def _asks_highest(self, question: str, lower_question: str) -> bool:
        return "最高" in question or "最好" in question or "highest" in lower_question or "best" in lower_question

    def _asks_lowest(self, question: str, lower_question: str) -> bool:
        return "最低" in question or "最差" in question or "lowest" in lower_question or "worst" in lower_question

    def _citation(self, item: Evidence) -> str:
        return f"[doc={item.doc_id}][page={item.page_id}][block={item.block_id}]"

    def _shorten(self, text: str, limit: int = 180) -> str:
        compact = " ".join(re.sub(r"<[^>]+>", " ", text).split())
        if len(compact) <= limit:
            return compact
        return f"{compact[:limit].rstrip()}..."
