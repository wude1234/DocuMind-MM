from __future__ import annotations

import argparse
import hashlib
import re
import shutil
import time
from pathlib import Path

from src.config import settings
from src.registry import JsonRegistry
from src.service import DocuMindService


def main() -> None:
    args = parse_args()
    pdf_dir = Path(args.pdf_dir).expanduser().resolve()
    if not pdf_dir.exists():
        raise SystemExit(f"PDF directory not found: {pdf_dir}")

    pdf_paths = sorted(pdf_dir.glob("*.pdf"))
    if args.limit:
        pdf_paths = pdf_paths[: args.limit]
    if not pdf_paths:
        print(f"no pdf files found: {pdf_dir}")
        return

    registry = JsonRegistry(settings.registry_dir / "documents.json")
    plan = [(path, make_doc_id(path, prefix=args.doc_id_prefix)) for path in pdf_paths]
    if args.dry_run:
        for path, doc_id in plan:
            print(f"{doc_id}\t{path}")
        return

    service = DocuMindService()
    for index, (pdf_path, doc_id) in enumerate(plan, start=1):
        if args.skip_existing and is_indexed(registry, service, doc_id):
            print(f"[{index}/{len(plan)}] skip indexed: {doc_id}")
            continue

        target_path = settings.upload_dir / f"{doc_id}.pdf"
        target_path.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(pdf_path, target_path)

        print(f"[{index}/{len(plan)}] indexing {pdf_path.name} -> {doc_id}")
        started = time.time()
        try:
            result = service.upload_pdf(
                pdf_path=target_path,
                doc_id=doc_id,
                parser_backend=args.parser_backend,
            )
        except Exception as exc:
            registry.set(doc_id, {
                "doc_id": doc_id,
                "filename": pdf_path.name,
                "parser_backend": args.parser_backend,
                "error": str(exc),
                "updated_at": time.time(),
            })
            print(f"[{index}/{len(plan)}] failed {doc_id}: {exc}")
            if args.stop_on_error:
                raise
            continue

        registry.set(result.doc_id, {
            "doc_id": result.doc_id,
            "filename": pdf_path.name,
            "page_count": result.page_count,
            "block_count": result.block_count,
            "parser_backend": result.parser_backend,
            "page_image_count": result.page_image_count,
            "visual_index_count": result.visual_index_count,
            "visual_index_error": result.visual_index_error,
            "source_path": str(pdf_path),
            "updated_at": time.time(),
        })
        elapsed = time.time() - started
        print(
            f"[{index}/{len(plan)}] done {doc_id}: "
            f"pages={result.page_count} blocks={result.block_count} "
            f"visual_pages={result.visual_index_count} elapsed={elapsed:.1f}s"
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Batch index a directory of PDF files.")
    parser.add_argument("--pdf-dir", default=str(settings.root_dir / "pdf"))
    parser.add_argument("--parser-backend", default=settings.parser_backend)
    parser.add_argument("--doc-id-prefix", default="")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--skip-existing", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--stop-on-error", action="store_true")
    return parser.parse_args()


def make_doc_id(pdf_path: Path, prefix: str = "") -> str:
    stem = pdf_path.stem.lower()
    slug = re.sub(r"[^a-z0-9]+", "_", stem).strip("_")
    slug = re.sub(r"_+", "_", slug)
    digest = hashlib.sha1(str(pdf_path).encode("utf-8")).hexdigest()[:8]
    parts = [part for part in [prefix.strip("_"), slug[:80].strip("_"), digest] if part]
    return "_".join(parts) if parts else f"doc_{digest}"


def is_indexed(registry: JsonRegistry, service: DocuMindService, doc_id: str) -> bool:
    document = registry.get(doc_id)
    status = service.document_status(document=document, doc_id=doc_id)
    return bool(status.get("index_ready"))


if __name__ == "__main__":
    main()
