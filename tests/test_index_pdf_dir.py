from __future__ import annotations

from pathlib import Path

from scripts.index_pdf_dir import make_doc_id


def test_make_doc_id_is_stable_ascii_and_unique() -> None:
    first = make_doc_id(Path("/tmp/pdf/Yao 等 - 2026 - Prompt Reinjection.pdf"))
    second = make_doc_id(Path("/tmp/other/Yao 等 - 2026 - Prompt Reinjection.pdf"))

    assert first.startswith("yao_2026_prompt_reinjection_")
    assert first != second
    assert all(char.isascii() and (char.isalnum() or char == "_") for char in first)
