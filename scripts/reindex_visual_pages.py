from __future__ import annotations

import argparse
import time
from pathlib import Path

from src.config import settings
from src.index.visual_index import RemoteVisualIndex
from src.registry import JsonRegistry


def main() -> None:
    args = parse_args()
    registry = JsonRegistry(settings.registry_dir / "documents.json")
    visual_index = RemoteVisualIndex(base_url=args.visual_index_url, timeout_sec=args.timeout)

    doc_ids = args.doc_ids or [
        document["doc_id"]
        for document in registry.all()
        if document.get("doc_id")
    ]
    if not doc_ids:
        print("no documents selected")
        return

    for position, doc_id in enumerate(doc_ids, start=1):
        document = registry.get(doc_id) or {"doc_id": doc_id}
        page_images = collect_page_images(doc_id)
        if not page_images:
            print(f"[{position}/{len(doc_ids)}] skip {doc_id}: no page images found")
            continue

        if args.dry_run:
            print(f"[{position}/{len(doc_ids)}] {doc_id}: {len(page_images)} page images")
            continue

        started = time.time()
        try:
            count = visual_index.add_pages(doc_id=doc_id, page_images=page_images)
            document.update({
                "doc_id": doc_id,
                "visual_index_count": count,
                "visual_index_error": None,
                "updated_at": time.time(),
            })
            registry.set(doc_id, document)
            elapsed = time.time() - started
            print(f"[{position}/{len(doc_ids)}] done {doc_id}: visual_pages={count} elapsed={elapsed:.1f}s")
        except Exception as exc:
            document.update({
                "doc_id": doc_id,
                "visual_index_count": 0,
                "visual_index_error": str(exc),
                "updated_at": time.time(),
            })
            registry.set(doc_id, document)
            print(f"[{position}/{len(doc_ids)}] failed {doc_id}: {exc}")
            if args.stop_on_error:
                raise


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Rebuild remote visual indexes from existing page images.")
    parser.add_argument("--doc-ids", nargs="*", default=[])
    parser.add_argument("--visual-index-url", default=settings.visual_index_url)
    parser.add_argument("--timeout", type=int, default=settings.visual_index_timeout_sec)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--stop-on-error", action="store_true")
    return parser.parse_args()


def collect_page_images(doc_id: str) -> dict[int, str]:
    page_images: dict[int, str] = {}
    prefix = f"{doc_id}_p"
    for image_path in sorted(settings.page_images_dir.glob(f"{prefix}*.png")):
        page_id = parse_page_id(image_path, prefix)
        if page_id is not None:
            page_images[page_id] = str(image_path)
    return dict(sorted(page_images.items()))


def parse_page_id(image_path: Path, prefix: str) -> int | None:
    stem = image_path.stem
    if not stem.startswith(prefix):
        return None
    page_text = stem[len(prefix):]
    if not page_text.isdigit():
        return None
    return int(page_text)


if __name__ == "__main__":
    main()
