from __future__ import annotations

import json

from src.registry import JsonRegistry
from src.schema import DocumentMetadata, UploadResult
from scripts.index_milvus_poc_docs import load_manifest, record_document


def test_load_milvus_manifest_requires_doc_id_and_pdf_path(tmp_path) -> None:
    manifest_path = tmp_path / "manifest.json"
    manifest_path.write_text(
        json.dumps([
            {
                "doc_id": "milvus_demo",
                "pdf_path": "/tmp/milvus_demo.pdf",
                "metadata": {"product": "Milvus"},
            }
        ]),
        encoding="utf-8",
    )

    manifest = load_manifest(manifest_path)

    assert manifest[0]["doc_id"] == "milvus_demo"
    assert manifest[0]["metadata"]["product"] == "Milvus"


def test_record_document_persists_business_metadata(tmp_path) -> None:
    registry = JsonRegistry(tmp_path / "documents.json")
    result = UploadResult(
        doc_id="milvus_demo",
        filename="milvus_demo.pdf",
        page_count=2,
        block_count=4,
        parser_backend="simple",
        page_image_count=2,
        visual_index_count=2,
        metadata=DocumentMetadata(
            product="Milvus",
            document_type="deployment",
            permission_group="tech_support",
        ),
    )

    record_document(registry, result, source_path=tmp_path / "milvus_demo.pdf")

    stored = registry.get("milvus_demo")
    assert stored is not None
    assert stored["metadata"]["product"] == "Milvus"
    assert stored["product"] == "Milvus"
    assert stored["document_type"] == "deployment"
    assert stored["permission_group"] == "tech_support"
