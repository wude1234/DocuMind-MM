from __future__ import annotations

import json
from pathlib import Path
from typing import List

import fitz

from src.config import settings
from src.parser.base import BaseParser
from src.parser.page_renderer import PageRenderer
from src.schema import DocumentBlock


class SimplePDFParser(BaseParser):
    def __init__(self, chunk_size: int | None = None, chunk_overlap: int | None = None) -> None:
        self.chunk_size = chunk_size or settings.chunk_size
        self.chunk_overlap = chunk_overlap or settings.chunk_overlap
        self.page_renderer = PageRenderer()

    def parse(self, pdf_path: str | Path, doc_id: str) -> List[DocumentBlock]:
        document = fitz.open(str(pdf_path))
        blocks: List[DocumentBlock] = []
        page_images = (
            self.page_renderer.render(pdf_path=pdf_path, doc_id=doc_id)
            if settings.render_page_images
            else {}
        )

        try:
            for page_index in range(len(document)):
                page_text = self._normalize_text(document[page_index].get_text("text"))
                if not page_text:
                    continue

                for chunk_index, chunk_text in enumerate(self._split_text(page_text)):
                    blocks.append(
                        DocumentBlock(
                            doc_id=doc_id,
                            page_id=page_index + 1,
                            block_id=f"{doc_id}_p{page_index + 1}_b{chunk_index}",
                        block_type="paragraph",
                        text=chunk_text,
                        bbox=None,
                        image_path=page_images.get(page_index + 1),
                    )
                )

            self._dump_blocks(doc_id, blocks)
            return blocks
        finally:
            document.close()

    def _split_text(self, text: str) -> List[str]:
        chunks: List[str] = []
        start = 0
        text_length = len(text)

        while start < text_length:
            target_end = min(start + self.chunk_size, text_length)
            end = self._find_breakpoint(text, start, target_end)
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)

            if end >= text_length:
                break

            start = max(end - self.chunk_overlap, start + 1)

        return chunks

    def _find_breakpoint(self, text: str, start: int, target_end: int) -> int:
        if target_end >= len(text):
            return len(text)

        window = text[start:target_end]
        markers = ["\n\n", "\n", "。", "！", "？", ".", "!", "?", ";", "；", " "]

        for marker in markers:
            index = window.rfind(marker)
            if index > len(window) // 2:
                return start + index + len(marker)

        return target_end

    def _normalize_text(self, text: str) -> str:
        lines = [line.strip() for line in text.splitlines()]
        return "\n".join(line for line in lines if line)

    def _dump_blocks(self, doc_id: str, blocks: List[DocumentBlock]) -> None:
        output_path = settings.blocks_dir / f"{doc_id}.jsonl"
        with output_path.open("w", encoding="utf-8") as handle:
            for block in blocks:
                handle.write(json.dumps(block.model_dump(), ensure_ascii=False) + "\n")
