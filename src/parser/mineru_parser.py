from __future__ import annotations

import json
from pathlib import Path
from typing import List

from src.config import settings
from src.parser.base import BaseParser
from src.schema import DocumentBlock


class MinerUParser(BaseParser):
    def __init__(self, output_root: str | Path | None = None) -> None:
        self.output_root = Path(output_root or (settings.blocks_dir.parent / "mineru_outputs"))
        self.output_root.mkdir(parents=True, exist_ok=True)

    def parse(self, pdf_path: str | Path, doc_id: str) -> List[DocumentBlock]:
        pdf_path = Path(pdf_path)
        candidates = self._candidate_paths(doc_id, pdf_path.stem)
        source_path = next((path for path in candidates if path.exists()), None)
        if source_path is None:
            raise FileNotFoundError(f"MinerU output not found for doc_id={doc_id}")

        if source_path.suffix == ".jsonl":
            return self._parse_content_list_jsonl(source_path, doc_id)

        if source_path.name.endswith("content_list_v2.json"):
            return self._parse_content_list_v2(source_path, doc_id)

        if source_path.name.endswith("content_list.json"):
            return self._parse_content_list(source_path, doc_id)

        if source_path.name.endswith("middle.json"):
            return self._parse_middle_json(source_path, doc_id)

        raise ValueError(f"Unsupported MinerU output: {source_path}")

    def _candidate_paths(self, doc_id: str, stem: str) -> List[Path]:
        direct_candidates = [
            self.output_root / doc_id / f"{stem}_content_list_v2.json",
            self.output_root / doc_id / f"{stem}_content_list.json",
            self.output_root / doc_id / f"{stem}_middle.json",
            self.output_root / doc_id / f"{stem}_content_list.jsonl",
            self.output_root / f"{stem}_content_list_v2.json",
            self.output_root / f"{stem}_content_list.json",
            self.output_root / f"{stem}_middle.json",
            self.output_root / f"{stem}_content_list.jsonl",
        ]
        recursive_candidates = sorted(self.output_root.rglob(f"{stem}_*.json"))
        recursive_candidates.extend(sorted(self.output_root.rglob(f"{stem}_*.jsonl")))
        return direct_candidates + recursive_candidates

    def _parse_content_list_jsonl(self, path: Path, doc_id: str) -> List[DocumentBlock]:
        blocks: List[DocumentBlock] = []
        with path.open("r", encoding="utf-8") as handle:
            for index, line in enumerate(handle):
                if not line.strip():
                    continue
                item = json.loads(line)
                text = self._extract_text_from_item(item)
                if not text:
                    continue
                blocks.append(
                    DocumentBlock(
                        doc_id=doc_id,
                        page_id=int(item.get("page_idx", 0)) + 1,
                        block_id=f"{doc_id}_mineru_{index}",
                        block_type=item.get("type", "paragraph"),
                        text=text,
                        bbox=item.get("bbox"),
                        image_path=self._resolve_image_path(path, item.get("img_path") or item.get("image_path")),
                    )
                )
        return blocks

    def _parse_content_list_v2(self, path: Path, doc_id: str) -> List[DocumentBlock]:
        data = json.loads(path.read_text(encoding="utf-8"))
        blocks: List[DocumentBlock] = []
        for page_index, page_items in enumerate(data):
            for index, item in enumerate(page_items):
                content = item.get("content", {})
                text = self._extract_text_from_content(item.get("type", ""), content)
                if not text:
                    continue
                blocks.append(
                    DocumentBlock(
                        doc_id=doc_id,
                        page_id=page_index + 1,
                        block_id=f"{doc_id}_mineru_{page_index}_{index}",
                        block_type=item.get("type", "paragraph"),
                        text=text,
                        bbox=item.get("bbox"),
                        image_path=self._resolve_image_path(path, content.get("image_path")),
                    )
                )
        return blocks

    def _parse_content_list(self, path: Path, doc_id: str) -> List[DocumentBlock]:
        data = json.loads(path.read_text(encoding="utf-8"))
        blocks: List[DocumentBlock] = []
        for index, item in enumerate(data):
            text = self._extract_text_from_item(item)
            if not text:
                continue
            blocks.append(
                DocumentBlock(
                    doc_id=doc_id,
                    page_id=int(item.get("page_idx", 0)) + 1,
                    block_id=f"{doc_id}_mineru_{index}",
                    block_type=item.get("type", "paragraph"),
                    text=text,
                    bbox=item.get("bbox"),
                    image_path=self._resolve_image_path(path, item.get("img_path") or item.get("image_path")),
                )
            )
        return blocks

    def _parse_middle_json(self, path: Path, doc_id: str) -> List[DocumentBlock]:
        data = json.loads(path.read_text(encoding="utf-8"))
        blocks: List[DocumentBlock] = []
        for page in data.get("pdf_info", []):
            page_id = int(page.get("page_idx", 0)) + 1
            for index, block in enumerate(page.get("para_blocks", [])):
                text = self._extract_text_from_item(block)
                if not text:
                    continue
                blocks.append(
                    DocumentBlock(
                        doc_id=doc_id,
                        page_id=page_id,
                        block_id=f"{doc_id}_mineru_{page_id}_{index}",
                        block_type=block.get("type", "paragraph"),
                        text=text,
                        bbox=block.get("bbox"),
                        image_path=None,
                    )
                )
        return blocks

    def _extract_text_from_item(self, item: dict) -> str:
        if "text" in item and isinstance(item["text"], str):
            return item["text"].strip()

        if "content" in item and isinstance(item["content"], str):
            return item["content"].strip()

        top_level_parts = []
        for key in (
            "table_caption",
            "table_body",
            "table_footnote",
            "image_caption",
            "image_footnote",
            "chart_caption",
            "chart_footnote",
            "equation",
            "code_body",
            "code_caption",
        ):
            value = item.get(key)
            if isinstance(value, list):
                top_level_parts.extend(str(part) for part in value if part)
            elif value:
                top_level_parts.append(str(value))
        if top_level_parts:
            return "\n".join(top_level_parts).strip()

        lines = []
        for line in item.get("lines", []):
            for span in line.get("spans", []):
                content = span.get("content")
                if content:
                    lines.append(str(content))
        return "\n".join(lines).strip()

    def _extract_text_from_content(self, block_type: str, content: dict) -> str:
        if block_type in {"text", "title", "index", "list"}:
            return str(content.get("text") or content.get("content") or "").strip()
        if block_type in {"image", "chart"}:
            parts = []
            for key in ("image_caption", "image_footnote", "chart_caption", "chart_footnote"):
                value = content.get(key)
                if isinstance(value, list):
                    parts.extend([str(item) for item in value if item])
                elif value:
                    parts.append(str(value))
            if content.get("text"):
                parts.append(str(content["text"]))
            return "\n".join(parts).strip()
        if block_type == "table":
            parts = []
            for key in ("table_caption", "table_footnote", "table_body"):
                value = content.get(key)
                if isinstance(value, list):
                    parts.extend([str(item) for item in value if item])
                elif value:
                    parts.append(str(value))
            return "\n".join(parts).strip()
        if content.get("text"):
            return str(content["text"]).strip()
        if content.get("content"):
            return str(content["content"]).strip()
        return ""

    def _resolve_image_path(self, source_path: Path, image_path: str | None) -> str | None:
        if not image_path:
            return None

        path = Path(image_path)
        if path.is_absolute():
            return str(path)

        return str((source_path.parent / path).resolve())
