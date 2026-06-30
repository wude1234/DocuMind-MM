from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from src.config import settings
from src.registry import JsonRegistry
from src.schema import DocumentMetadata, UploadResult
from src.service import DocuMindService


def main() -> None:
    args = parse_args()
    results = index_manifest(
        manifest_path=Path(args.manifest),
        parser_backend=args.parser_backend,
        limit=args.limit,
        persistent_index=not args.ephemeral,
    )
    print(json.dumps(results, ensure_ascii=False, indent=2))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Index curated Milvus POC PDFs with business metadata.")
    parser.add_argument("--manifest", default="data/milvus_poc/manifest.json")
    parser.add_argument("--parser-backend", default="simple", choices=["simple", "mineru"])
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--ephemeral", action="store_true", help="Use in-memory Chroma; useful for tests.")
    return parser.parse_args()


def index_manifest(
    manifest_path: Path,
    parser_backend: str = "simple",
    limit: int = 0,
    persistent_index: bool = True,
) -> dict:
    manifest = load_manifest(manifest_path)
    if limit > 0:
        manifest = manifest[:limit]

    service = DocuMindService(persistent_index=persistent_index)
    documents = JsonRegistry(settings.registry_dir / "documents.json")
    indexed = []
    errors = []

    for item in manifest:
        pdf_path = Path(item["pdf_path"])
        doc_id = item["doc_id"]
        metadata = DocumentMetadata(**item.get("metadata", {}))
        try:
            if not pdf_path.exists():
                raise FileNotFoundError(f"PDF not found: {pdf_path}")
            result = service.upload_pdf(
                pdf_path=pdf_path,
                doc_id=doc_id,
                parser_backend=parser_backend,
                metadata=metadata,
            )
            record_document(documents, result, source_path=pdf_path)
            indexed.append(result.model_dump())
        except Exception as exc:
            errors.append({
                "doc_id": doc_id,
                "pdf_path": str(pdf_path),
                "error": str(exc),
            })

    return {
        "manifest": str(manifest_path),
        "parser_backend": parser_backend,
        "indexed_count": len(indexed),
        "error_count": len(errors),
        "indexed": indexed,
        "errors": errors,
    }


def load_manifest(manifest_path: Path) -> list[dict]:
    payload = json.loads(manifest_path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise ValueError("Milvus POC manifest must be a list.")
    for item in payload:
        if not item.get("doc_id") or not item.get("pdf_path"):
            raise ValueError("Each manifest item must contain doc_id and pdf_path.")
    return payload


def record_document(documents: JsonRegistry, result: UploadResult, source_path: Path) -> None:
    documents.set(result.doc_id, {
        "doc_id": result.doc_id,
        "filename": result.filename,
        "page_count": result.page_count,
        "block_count": result.block_count,
        "parser_backend": result.parser_backend,
        "page_image_count": result.page_image_count,
        "visual_index_count": result.visual_index_count,
        "visual_index_error": result.visual_index_error,
        "source_path": str(source_path),
        "metadata": result.metadata.model_dump(),
        **result.metadata.compact(),
        "updated_at": time.time(),
    })


if __name__ == "__main__":
    main()
