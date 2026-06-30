from __future__ import annotations

from pathlib import Path
from typing import Dict

import fitz

from src.config import settings


class PageRenderer:
    def __init__(self, output_dir: str | Path | None = None, dpi: int | None = None) -> None:
        self.output_dir = Path(output_dir or settings.page_images_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.dpi = dpi or settings.page_image_dpi

    def render(self, pdf_path: str | Path, doc_id: str) -> Dict[int, str]:
        pdf_path = Path(pdf_path)
        document = fitz.open(str(pdf_path))
        page_images: Dict[int, str] = {}

        try:
            zoom = self.dpi / 72.0
            matrix = fitz.Matrix(zoom, zoom)
            for page_index in range(len(document)):
                page = document[page_index]
                pixmap = page.get_pixmap(matrix=matrix, alpha=False)
                image_path = self.output_dir / f"{doc_id}_p{page_index + 1}.png"
                pixmap.save(str(image_path))
                page_images[page_index + 1] = str(image_path)
        finally:
            document.close()

        return page_images
