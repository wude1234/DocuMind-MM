from __future__ import annotations

from pathlib import Path

import pytest

from src.parser.page_renderer import PageRenderer

fitz = pytest.importorskip("fitz")


def _make_pdf(path: Path) -> None:
    document = fitz.open()
    document.new_page().insert_text((72, 72), "page one")
    document.new_page().insert_text((72, 72), "page two")
    document.save(str(path))
    document.close()


def test_page_renderer_outputs_one_png_per_page(tmp_path: Path) -> None:
    pdf_path = tmp_path / "demo.pdf"
    output_dir = tmp_path / "page_images"
    _make_pdf(pdf_path)

    renderer = PageRenderer(output_dir=output_dir, dpi=72)
    page_images = renderer.render(pdf_path=pdf_path, doc_id="demo")

    assert sorted(page_images) == [1, 2]
    assert Path(page_images[1]).exists()
    assert Path(page_images[2]).suffix == ".png"
