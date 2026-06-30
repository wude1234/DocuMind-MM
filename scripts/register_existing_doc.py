from __future__ import annotations

import argparse
import time
from pathlib import Path

from src.config import settings
from src.registry import JsonRegistry


def main() -> None:
    args = parse_args()
    registry = JsonRegistry(settings.registry_dir / "documents.json")
    raw_pdf = settings.upload_dir / f"{args.doc_id}.pdf"
    page_count = count_pages(args.doc_id)
    block_count = count_indexed_blocks(args.doc_id)
    page_image_count = count_page_images(args.doc_id)
    registry.set(
        args.doc_id,
        {
            "doc_id": args.doc_id,
            "filename": raw_pdf.name if raw_pdf.exists() else f"{args.doc_id}.pdf",
            "page_count": page_count,
            "block_count": block_count,
            "parser_backend": args.parser_backend,
            "page_image_count": page_image_count,
            "visual_index_count": page_image_count,
            "visual_index_error": None,
            "updated_at": time.time(),
        },
    )
    print(f"registered {args.doc_id}: pages={page_count} blocks={block_count} images={page_image_count}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Register an already-indexed document for the UI.")
    parser.add_argument("doc_id")
    parser.add_argument("--parser-backend", default="mineru")
    return parser.parse_args()


def count_pages(doc_id: str) -> int:
    raw_pdf = settings.upload_dir / f"{doc_id}.pdf"
    if not raw_pdf.exists():
        return 0
    try:
        import fitz

        with fitz.open(raw_pdf) as document:
            return document.page_count
    except Exception:
        return 0


def count_page_images(doc_id: str) -> int:
    return len(list(settings.page_images_dir.glob(f"{doc_id}_p*.png")))


def count_indexed_blocks(doc_id: str) -> int:
    block_file = settings.blocks_dir / f"{doc_id}.jsonl"
    if block_file.exists():
        return sum(1 for _ in block_file.open("r", encoding="utf-8"))
    return 0


if __name__ == "__main__":
    main()
