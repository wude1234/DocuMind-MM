from __future__ import annotations

from pathlib import Path
import json

import pytest
from fastapi.testclient import TestClient

fitz = pytest.importorskip("fitz")

pytestmark = pytest.mark.slow


class DummyOllamaClient:
    def is_available(self) -> bool:
        return False

    def answer(self, question, retrieved_blocks):
        from src.schema import Evidence, QAResult

        return QAResult(
            answer="dummy answer",
            evidence=[
                Evidence(
                    page_id=block.page_id,
                    evidence_text=block.text,
                    block_id=block.block_id,
                    bbox=block.bbox,
                    image_path=block.image_path,
                    score=block.score,
                )
                for block in retrieved_blocks
            ],
            retrieval_debug={"reason": "dummy"},
            latency={},
        )


def _make_sample_pdf(path: Path) -> None:
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text(
        (72, 72),
        "DocuMind-MM sample PDF\nThis document explains the upload and query flow.\nThe answer should mention sample PDF.",
        fontsize=12,
    )
    doc.save(str(path))
    doc.close()


def test_upload_and_query(tmp_path, monkeypatch):
    sample_pdf = tmp_path / "sample.pdf"
    _make_sample_pdf(sample_pdf)

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm"
    settings.embedding_backend = "mock"
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.blocks_dir.mkdir(parents=True, exist_ok=True)
    settings.page_images_dir.mkdir(parents=True, exist_ok=True)
    settings.visualizations_dir.mkdir(parents=True, exist_ok=True)
    settings.chroma_dir.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    upload_result = service.upload_pdf(pdf_path=sample_pdf, doc_id="sample_doc")

    assert upload_result.doc_id == "sample_doc"
    assert upload_result.block_count >= 1
    assert upload_result.parser_backend == "simple"
    assert upload_result.page_image_count == 1
    assert upload_result.visual_index_count == 1
    assert upload_result.visual_index_error is None

    query_result = service.query(
        doc_id="sample_doc",
        question="这份文档讲了什么？",
        top_k=3,
    )

    assert query_result.answer.startswith("dummy answer")
    assert "[doc=sample_doc]" in query_result.answer
    assert query_result.retrieved_blocks
    assert query_result.evidence
    assert query_result.highlighted_image_path
    assert Path(query_result.highlighted_image_path).exists()
    assert query_result.retrieved_blocks[0].image_path
    assert Path(query_result.retrieved_blocks[0].image_path).exists()


def test_upload_and_hybrid_query_returns_page_candidates(tmp_path, monkeypatch):
    sample_pdf = tmp_path / "sample.pdf"
    _make_sample_pdf(sample_pdf)

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_hybrid")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")
    monkeypatch.setenv("VISUAL_INDEX_BACKEND", "mock")

    from src.config import settings
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_hybrid"
    settings.embedding_backend = "mock"
    settings.visual_index_backend = "mock"
    settings.render_page_images = True
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.blocks_dir.mkdir(parents=True, exist_ok=True)
    settings.page_images_dir.mkdir(parents=True, exist_ok=True)
    settings.visualizations_dir.mkdir(parents=True, exist_ok=True)
    settings.chroma_dir.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    service.upload_pdf(pdf_path=sample_pdf, doc_id="sample_doc")

    query_result = service.query(
        doc_id="sample_doc",
        question="这份文档讲了什么？",
        top_k=3,
        mode="hybrid",
    )

    assert query_result.mode == "hybrid"
    assert query_result.retrieved_pages
    assert query_result.retrieval_debug["hybrid"]["visual_topk"] >= 1
    assert query_result.retrieval_debug["retrieved_page_count"] >= 1
    assert query_result.retrieval_debug["hybrid"]["visual_error"] is None


def test_mineru_upload_attaches_page_images_and_highlight(tmp_path, monkeypatch):
    sample_pdf = tmp_path / "sample.pdf"
    mineru_root = tmp_path / "mineru_outputs"
    mineru_doc_dir = mineru_root / "sample_doc"
    _make_sample_pdf(sample_pdf)
    mineru_doc_dir.mkdir(parents=True, exist_ok=True)
    (mineru_doc_dir / "sample_content_list.json").write_text(
        json.dumps(
            [
                {
                    "type": "text",
                    "text": "DocuMind-MM sample PDF",
                    "bbox": [100, 100, 600, 160],
                    "page_idx": 0,
                }
            ],
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_mineru")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_mineru"
    settings.embedding_backend = "mock"
    settings.render_page_images = True
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.blocks_dir.mkdir(parents=True, exist_ok=True)
    settings.page_images_dir.mkdir(parents=True, exist_ok=True)
    settings.visualizations_dir.mkdir(parents=True, exist_ok=True)
    settings.chroma_dir.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    monkeypatch.setattr(service.mineru_runner, "run", lambda pdf_path, output_dir, backend: Path(output_dir))

    upload_result = service.upload_pdf(
        pdf_path=sample_pdf,
        doc_id="sample_doc",
        parser_backend="mineru",
        mineru_output_dir=mineru_root,
    )
    query_result = service.query(
        doc_id="sample_doc",
        question="这份文档讲了什么？",
        top_k=1,
    )

    assert upload_result.parser_backend == "mineru"
    assert upload_result.page_image_count == 1
    assert query_result.retrieved_blocks[0].image_path
    assert Path(query_result.retrieved_blocks[0].image_path).exists()
    assert query_result.highlighted_image_path
    assert Path(query_result.highlighted_image_path).exists()


class DummyUploadService:
    def __init__(self):
        self.deleted_docs = []
        self.rebuilt_docs = []
        self.uploaded_metadata = []

    def upload_pdf(self, pdf_path, doc_id, parser_backend=None, metadata=None):
        from src.schema import DocumentMetadata, UploadResult

        document_metadata = metadata if isinstance(metadata, DocumentMetadata) else DocumentMetadata(**(metadata or {}))
        self.uploaded_metadata.append(document_metadata)

        return UploadResult(
            doc_id=doc_id,
            filename=Path(pdf_path).name,
            page_count=1,
            block_count=1,
            parser_backend=parser_backend or "simple",
            page_image_count=1,
            visual_index_count=1,
            visual_index_error=None,
            metadata=document_metadata,
        )

    def health(self):
        return {"status": "ok"}

    def delete_document(self, doc_id):
        self.deleted_docs.append(doc_id)
        return {"doc_id": doc_id, "removed_files": []}

    def rebuild_document(self, doc_id, pdf_path=None, parser_backend=None, metadata=None):
        self.rebuilt_docs.append((doc_id, parser_backend))
        return self.upload_pdf(
            pdf_path=pdf_path or Path(f"{doc_id}.pdf"),
            doc_id=doc_id,
            parser_backend=parser_backend,
            metadata=metadata,
        )

    def document_status(self, document, doc_id):
        payload = dict(document or {})
        payload.update({
            "doc_id": doc_id,
            "raw_pdf_exists": True,
            "indexed_block_count": payload.get("block_count", 0),
            "indexed_page_count": payload.get("page_count", 0),
            "index_ready": payload.get("block_count", 0) > 0,
            "page_images_ready": True,
            "needs_rebuild": False,
        })
        return payload


def test_upload_async_status_success(tmp_path, monkeypatch):
    sample_pdf = tmp_path / "sample.pdf"
    _make_sample_pdf(sample_pdf)

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("REGISTRY_DIR", str(tmp_path / "registry"))
    from src.config import settings
    from api import create_app

    settings.upload_dir = tmp_path / "uploads"
    settings.registry_dir = tmp_path / "registry"
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.registry_dir.mkdir(parents=True, exist_ok=True)

    dummy_service = DummyUploadService()
    client = TestClient(create_app(service=dummy_service))
    with sample_pdf.open("rb") as handle:
        response = client.post(
            "/upload_async",
            files={"file": ("sample.pdf", handle, "application/pdf")},
            data={"doc_id": "async_doc", "parser_backend": "mineru"},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["doc_id"] == "async_doc"
    assert payload["phase"] == "queued"
    status_response = client.get(f"/status/{payload['task_id']}")

    assert status_response.status_code == 200
    status_payload = status_response.json()
    assert status_payload["status"] == "succeeded"
    assert status_payload["phase"] == "done"
    assert status_payload["result"]["doc_id"] == "async_doc"
    assert status_payload["result"]["parser_backend"] == "mineru"

    documents_response = client.get("/documents")
    assert documents_response.status_code == 200
    document_ids = {item["doc_id"] for item in documents_response.json()["documents"]}
    assert "async_doc" in document_ids

    document_response = client.get("/documents/async_doc")
    assert document_response.status_code == 200
    assert document_response.json()["visual_index_count"] == 1
    assert document_response.json()["index_ready"] is True

    rebuild_response = client.post("/documents/async_doc/rebuild")
    assert rebuild_response.status_code == 200
    assert rebuild_response.json()["doc_id"] == "async_doc"
    assert dummy_service.rebuilt_docs == [("async_doc", "mineru")]

    reloaded_client = TestClient(create_app(service=DummyUploadService()))
    reloaded_document_response = reloaded_client.get("/documents/async_doc")
    assert reloaded_document_response.status_code == 200
    assert reloaded_document_response.json()["doc_id"] == "async_doc"

    delete_response = client.delete("/documents/async_doc")
    assert delete_response.status_code == 200
    assert delete_response.json()["doc_id"] == "async_doc"
    assert dummy_service.deleted_docs == ["async_doc"]
    assert client.get("/documents/async_doc").status_code == 404


def test_upload_records_business_metadata(tmp_path, monkeypatch):
    sample_pdf = tmp_path / "sample.pdf"
    _make_sample_pdf(sample_pdf)

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("REGISTRY_DIR", str(tmp_path / "registry"))
    from src.config import settings
    from api import create_app

    settings.upload_dir = tmp_path / "uploads"
    settings.registry_dir = tmp_path / "registry"
    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.registry_dir.mkdir(parents=True, exist_ok=True)

    dummy_service = DummyUploadService()
    client = TestClient(create_app(service=dummy_service))
    with sample_pdf.open("rb") as handle:
        response = client.post(
            "/upload",
            files={"file": ("sample.pdf", handle, "application/pdf")},
            data={
                "doc_id": "milvus_deploy",
                "parser_backend": "simple",
                "product": "Milvus",
                "component": "standalone",
                "document_type": "deployment",
                "product_version": "v2.5",
                "source": "official_docs",
                "permission_group": "tech_support",
                "effective_status": "active",
            },
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["metadata"]["product"] == "Milvus"
    assert payload["metadata"]["document_type"] == "deployment"

    document_response = client.get("/documents/milvus_deploy")
    assert document_response.status_code == 200
    document = document_response.json()
    assert document["metadata"]["product"] == "Milvus"
    assert document["product"] == "Milvus"
    assert document["document_type"] == "deployment"
    assert dummy_service.uploaded_metadata[0].product == "Milvus"


def test_query_keeps_answer_cited_evidence_and_highlight(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_cited_evidence")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.schema import Evidence, QAResult, RetrievedBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_cited_evidence"
    settings.embedding_backend = "mock"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    class CitingClient:
        def is_available(self):
            return True

        def answer(self, question, retrieved_blocks):
            return QAResult(
                answer="答案依据 [E6]",
                evidence=[
                    Evidence(
                        page_id=block.page_id,
                        evidence_text=block.text,
                        block_id=block.block_id,
                        bbox=block.bbox,
                        image_path=block.image_path,
                        score=block.score,
                    )
                    for block in retrieved_blocks
                ],
                retrieval_debug={"reason": "test"},
            )

    service = DocuMindService(ollama_client=CitingClient(), persistent_index=False)
    image_path = tmp_path / "p6.png"
    image_path.write_bytes(b"not a real image")
    blocks = [
        RetrievedBlock(
            doc_id="doc",
            page_id=index,
            block_id=f"b{index}",
            text=f"block {index}",
            bbox=[1, 2, 3, 4],
            image_path=str(image_path) if index == 6 else None,
            score=1.0 / index,
        )
        for index in range(1, 8)
    ]
    monkeypatch.setattr(service.retriever, "search", lambda question, top_k, doc_id=None: blocks)

    result = service.query(question="问题", top_k=3, doc_id="doc")

    assert any(item.block_id == "b6" for item in result.evidence)
    assert result.evidence[0].block_id == "b6"
    assert result.highlighted_image_path == str(image_path)


def test_query_filters_by_document_metadata(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_query_metadata_filter")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.schema import DocumentBlock, DocumentMetadata
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_query_metadata_filter"
    settings.embedding_backend = "mock"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    service.text_index.add_blocks([
        DocumentBlock(
            doc_id="deploy_doc",
            page_id=1,
            block_id="deploy",
            text="Milvus Docker Compose deployment requires etcd and minio containers.",
            metadata=DocumentMetadata(product="Milvus", document_type="deployment"),
        )
    ])
    service.text_index.add_blocks([
        DocumentBlock(
            doc_id="search_doc",
            page_id=1,
            block_id="search",
            text="Milvus hybrid search combines dense and sparse vector search.",
            metadata=DocumentMetadata(product="Milvus", document_type="search"),
        )
    ])

    result = service.query(
        question="Milvus hybrid search 是什么？",
        top_k=5,
        metadata_filter=DocumentMetadata(document_type="search"),
    )

    assert result.retrieved_blocks
    assert {block.block_id for block in result.retrieved_blocks} == {"search"}
    assert result.retrieved_blocks[0].metadata.document_type == "search"
    assert result.retrieval_debug["metadata_filter"] == {"document_type": "search"}


def test_query_corrects_numeric_answer_from_evidence(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_numeric_guard")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.schema import Evidence, QAResult, RetrievedBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_numeric_guard"
    settings.embedding_backend = "mock"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    class WrongNumericClient:
        def is_available(self):
            return True

        def answer(self, question, retrieved_blocks):
            block = retrieved_blocks[0]
            return QAResult(
                answer="提升了 45.25%。依据：[E1]",
                evidence=[
                    Evidence(
                        page_id=block.page_id,
                        evidence_text=block.text,
                        block_id=block.block_id,
                        score=block.score,
                    )
                ],
                retrieval_debug={"reason": "test"},
            )

    service = DocuMindService(ollama_client=WrongNumericClient(), persistent_index=False)
    blocks = [
        RetrievedBlock(
            doc_id="doc",
            page_id=7,
            block_id="table-1",
            text="Table 1 shows a 120.7% improvement over SDXL in GenEval.",
            score=1.0,
        )
    ]
    monkeypatch.setattr(service.retriever, "search", lambda question, top_k, doc_id=None: blocks)

    result = service.query(
        question="表 1 中 TokeBi 相比 SDXL 在 GenEval 上提升了多少？",
        top_k=1,
        doc_id="doc",
    )

    assert "120.7%" in result.answer
    assert "45.25%" not in result.answer
    validation = result.retrieval_debug["answer_validation"]
    assert validation["numeric_check"] is True
    assert validation["rewritten"] is True
    assert validation["reason"] == "structured_extraction"
    assert validation["structured_answer"] is True
    assert validation["evidence_page"] == 7


def test_query_preserves_missing_evidence_terms(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_term_guard")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.schema import Evidence, QAResult, RetrievedBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_term_guard"
    settings.embedding_backend = "mock"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    class TranslatedTermClient:
        def is_available(self):
            return True

        def answer(self, question, retrieved_blocks):
            block = retrieved_blocks[0]
            return QAResult(
                answer="局限是多个属性、计数和空间关系处理不稳定。",
                evidence=[
                    Evidence(
                        page_id=block.page_id,
                        evidence_text=block.text,
                        block_id=block.block_id,
                        score=block.score,
                    )
                ],
                retrieval_debug={"reason": "test"},
            )

    service = DocuMindService(ollama_client=TranslatedTermClient(), persistent_index=False)
    blocks = [
        RetrievedBlock(
            doc_id="doc",
            page_id=23,
            block_id="limitations",
            text="TokeBi struggles when multiple attributes describe a single object and has limitations in counting and spatial relationships.",
            score=1.0,
        )
    ]
    monkeypatch.setattr(service.retriever, "search", lambda question, top_k, doc_id=None: blocks)

    result = service.query(question="论文提到 TokeBi 的局限是什么？", top_k=1, doc_id="doc")

    assert "multiple attributes" in result.answer
    assert "counting" in result.answer
    assert "spatial relationships" in result.answer
    term_check = result.retrieval_debug["answer_validation"]["term_check"]
    assert term_check["rewritten"] is True


def test_query_extracts_table_cell_value_instead_of_first_percentage(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_table_cell_guard")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.schema import Evidence, QAResult, RetrievedBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_table_cell_guard"
    settings.embedding_backend = "mock"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    class WrongTableClient:
        def is_available(self):
            return True

        def answer(self, question, retrieved_blocks):
            return QAResult(
                answer="答案是 44.6%。依据：[E1]",
                evidence=[
                    Evidence(
                        page_id=7,
                        evidence_text=(
                            "Table 2: achieving gains of up to 44.6%. "
                            "<table><tr><td>Method</td><td>VIEScore</td></tr>"
                            "<tr><td>TokeBi (Ours)</td><td>7.020</td></tr></table>"
                        ),
                        block_id="table-2",
                        score=1.0,
                    )
                ],
                retrieval_debug={"reason": "test"},
            )

    service = DocuMindService(ollama_client=WrongTableClient(), persistent_index=False)
    blocks = [
        RetrievedBlock(
            doc_id="doc",
            page_id=7,
            block_id="table-2",
            text=(
                "Table 2: achieving gains of up to 44.6%. "
                "<table><tr><td>Method</td><td>VIEScore</td></tr>"
                "<tr><td>TokeBi (Ours)</td><td>7.020</td></tr></table>"
            ),
            score=1.0,
        )
    ]
    monkeypatch.setattr(service.retriever, "search", lambda question, top_k, doc_id=None: blocks)
    monkeypatch.setattr(service.retriever, "keyword_search", lambda question, top_k, doc_id=None, page_ids=None: [])

    result = service.query(
        question="Table 2 中 TokeBi 在 3×3 prompts 上的 VIEScore 是多少？",
        top_k=1,
        doc_id="doc",
    )

    assert "7.020" in result.answer
    assert "44.6%" not in result.answer.split("依据：", 1)[0]
    validation = result.retrieval_debug["answer_validation"]
    assert validation["structured_answer"] is True
    assert validation["reason"] == "structured_extraction"


def test_query_extracts_user_study_answer_from_multiple_evidence_items(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_user_study_guard")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.schema import Evidence, QAResult, RetrievedBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_user_study_guard"
    settings.embedding_backend = "mock"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    class WrongUserStudyClient:
        def is_available(self):
            return True

        def answer(self, question, retrieved_blocks):
            return QAResult(
                answer="答案是 120.7%。依据：[E1]",
                evidence=[
                    Evidence(page_id=22, evidence_text="Human evaluation used 143 participants.", block_id="participants"),
                    Evidence(
                        page_id=24,
                        evidence_text=(
                            "Table S5: User study. <table><tr><td>TokeBi (Ours)</td>"
                            "<td>39.34</td><td>64.16</td></tr></table>"
                        ),
                        block_id="table-s5",
                    ),
                ],
                retrieval_debug={"reason": "test"},
            )

    service = DocuMindService(ollama_client=WrongUserStudyClient(), persistent_index=False)
    blocks = [
        RetrievedBlock(doc_id="doc", page_id=22, block_id="participants", text="Human evaluation used 143 participants.", score=1.0),
        RetrievedBlock(
            doc_id="doc",
            page_id=24,
            block_id="table-s5",
            text="Table S5: User study. <table><tr><td>TokeBi (Ours)</td><td>39.34</td><td>64.16</td></tr></table>",
            score=0.9,
        ),
    ]
    monkeypatch.setattr(service.retriever, "search", lambda question, top_k, doc_id=None: blocks)
    monkeypatch.setattr(service.retriever, "keyword_search", lambda question, top_k, doc_id=None, page_ids=None: [])

    result = service.query(
        question="用户研究中有多少参与者，TokeBi 的语义对齐得分是多少？",
        top_k=2,
        doc_id="doc",
    )

    assert "143 participants" in result.answer
    assert "64.16" in result.answer
    assert "120.7%" not in result.answer.split("依据：", 1)[0]
    assert result.retrieval_debug["answer_validation"]["structured_answer"] is True


def test_text_query_injects_title_block_for_title_questions(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm_title_injection")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")
    monkeypatch.setenv("RERANKER_BACKEND", "lexical")
    monkeypatch.setenv("MULTI_HYBRID_PER_DOC_K", "2")

    from src.config import settings
    from src.schema import DocumentBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm_title_injection"
    settings.embedding_backend = "mock"
    settings.reranker_backend = "lexical"
    settings.multi_hybrid_per_doc_k = 2
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    service.text_index.add_blocks(
        [
            DocumentBlock(
                doc_id="doc",
                page_id=1,
                block_id="title",
                text="Geometrical Properties of Text Token Embeddings for Strong Semantic Binding in Text-to-Image Generation",
            ),
            DocumentBlock(
                doc_id="doc",
                page_id=3,
                block_id="figure",
                text="Figure 1 discusses text token embeddings and semantic binding.",
            ),
        ]
    )

    result = service.query(question="这篇论文的标题是什么？", top_k=1, doc_id="doc")

    assert result.retrieved_blocks[0].block_id == "title"
    assert result.evidence[0].block_id == "title"


def test_multi_hybrid_query_retrieves_evidence_from_multiple_documents(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_multi_hybrid")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")
    monkeypatch.setenv("VISUAL_INDEX_BACKEND", "mock")
    monkeypatch.setenv("RERANKER_BACKEND", "lexical")

    from src.config import settings
    from src.schema import DocumentBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_multi_hybrid"
    settings.embedding_backend = "mock"
    settings.visual_index_backend = "mock"
    settings.reranker_backend = "lexical"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    service.text_index.add_blocks([
        DocumentBlock(
            doc_id="paper_a",
            page_id=1,
            block_id="method",
            text="Paper A proposes a retrieval augmented document QA method.",
        )
    ])
    service.text_index.add_blocks([
        DocumentBlock(
            doc_id="paper_b",
            page_id=2,
            block_id="table",
            text="Paper B reports Table 1 with GenEval and TokeBi results.",
        )
    ])

    result = service.query(
        question="比较两个文档的方法和 Table 1 结果",
        top_k=4,
        doc_ids=["paper_a", "paper_b"],
        mode="multi-hybrid",
    )

    assert result.mode == "multi-hybrid"
    assert result.doc_id is None
    assert result.doc_ids == ["paper_a", "paper_b"]
    assert {block.doc_id for block in result.retrieved_blocks} == {"paper_a", "paper_b"}
    assert {item.doc_id for item in result.evidence} == {"paper_a", "paper_b"}
    assert result.retrieval_debug["hybrid"]["doc_count"] == 2
    assert result.retrieval_debug["hybrid"]["per_doc_k"] == 4
    assert set(result.retrieval_debug["hybrid"]["per_doc"]) == {"paper_a", "paper_b"}


def test_multi_hybrid_query_routes_documents_when_doc_ids_are_missing(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_multi_hybrid_router")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")
    monkeypatch.setenv("VISUAL_INDEX_BACKEND", "none")
    monkeypatch.setenv("RERANKER_BACKEND", "lexical")
    monkeypatch.setenv("DOC_ROUTER_TOP_N", "1")
    monkeypatch.setenv("DOC_ROUTER_DENSE_TOP_K", "0")

    from src.config import settings
    from src.schema import DocumentBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_multi_hybrid_router"
    settings.embedding_backend = "mock"
    settings.visual_index_backend = "none"
    settings.reranker_backend = "lexical"
    settings.doc_router_top_n = 1
    settings.doc_router_dense_top_k = 0
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    service.text_index.add_blocks([
        DocumentBlock(
            doc_id="cross_modal",
            page_id=1,
            block_id="title",
            text="Rethinking Cross-Modal Interaction in Multimodal Diffusion Transformers",
        ),
    ])
    service.text_index.add_blocks([
        DocumentBlock(
            doc_id="prompt_reinjection",
            page_id=1,
            block_id="title",
            text="Prompt Reinjection: Alleviating Prompt Forgetting in Multimodal Diffusion Transformers",
        ),
        DocumentBlock(
            doc_id="prompt_reinjection",
            page_id=2,
            block_id="abstract",
            text="Prompt reinjection alleviates prompt forgetting in diffusion transformers.",
        ),
    ])

    result = service.query(
        question="哪篇论文解决 prompt forgetting 提示遗忘？",
        top_k=2,
        mode="multi-hybrid",
    )

    assert result.mode == "multi-hybrid"
    assert result.doc_ids == ["prompt_reinjection"]
    assert {block.doc_id for block in result.retrieved_blocks} == {"prompt_reinjection"}
    assert result.retrieval_debug["hybrid"]["router"]["reason"] == "routed"
    assert result.retrieval_debug["hybrid"]["router"]["routed_doc_ids"] == ["prompt_reinjection"]


def test_query_attaches_location_citations_and_evidence_paths(tmp_path, monkeypatch):
    sample_pdf = tmp_path / "sample.pdf"
    _make_sample_pdf(sample_pdf)

    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_locations")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")
    monkeypatch.setenv("VISUAL_INDEX_BACKEND", "none")

    from src.config import settings
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_locations"
    settings.embedding_backend = "mock"
    settings.visual_index_backend = "none"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    target_pdf = settings.upload_dir / "sample_doc.pdf"
    target_pdf.write_bytes(sample_pdf.read_bytes())
    service.upload_pdf(pdf_path=target_pdf, doc_id="sample_doc")

    result = service.query(doc_id="sample_doc", question="这份文档讲了什么？", top_k=1)

    assert "[doc=sample_doc]" in result.answer
    assert result.evidence[0].pdf_path == str(target_pdf)
    assert result.evidence[0].highlighted_image_path


def test_summary_card_and_comparison_table(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_summary_compare")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")
    monkeypatch.setenv("VISUAL_INDEX_BACKEND", "none")

    from src.config import settings
    from src.schema import DocumentBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.registry_dir = tmp_path / "registry"
    settings.collection_name = "test_documind_summary_compare"
    settings.embedding_backend = "mock"
    settings.visual_index_backend = "none"
    settings.registry_dir.mkdir(parents=True, exist_ok=True)
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    service.text_index.add_blocks([
        DocumentBlock(doc_id="paper_a", page_id=1, block_id="title", text="Prompt Reinjection for Diffusion"),
        DocumentBlock(doc_id="paper_a", page_id=2, block_id="method", text="Method: prompt reinjection alleviates prompt forgetting."),
        DocumentBlock(doc_id="paper_a", page_id=3, block_id="dataset", text="Evaluation uses GenEval benchmark prompts."),
    ])
    service.text_index.add_blocks([
        DocumentBlock(doc_id="paper_b", page_id=1, block_id="title", text="Cross-Modal Interaction in MMDiT"),
        DocumentBlock(doc_id="paper_b", page_id=2, block_id="method", text="Method: analyzes cross-modal interaction attention."),
        DocumentBlock(doc_id="paper_b", page_id=3, block_id="dataset", text="Experiments include image editing and diffusion transformer benchmarks."),
    ])

    card = service.build_summary_card("paper_a")
    result = service.query(
        question="比较这几篇论文的方法、数据集、指标、局限",
        top_k=2,
        doc_ids=["paper_a", "paper_b"],
        mode="multi-hybrid",
    )

    assert card.title == "Prompt Reinjection for Diffusion"
    assert "结构化对比" in result.answer
    assert "| 文档 | 方法 | 数据集/任务 | 实验/指标 | 局限 |" in result.answer


def test_document_status_detects_missing_artifacts(tmp_path, monkeypatch):
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_status")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")

    from src.config import settings
    from src.schema import DocumentBlock
    from src.service import DocuMindService

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_status"
    settings.embedding_backend = "mock"
    for path in [
        settings.upload_dir,
        settings.blocks_dir,
        settings.page_images_dir,
        settings.visualizations_dir,
        settings.chroma_dir,
    ]:
        path.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    service.text_index.add_blocks([
        DocumentBlock(doc_id="doc", page_id=1, block_id="b1", text="indexed block"),
    ])

    status = service.document_status({"doc_id": "doc", "page_count": 2, "block_count": 1}, "doc")

    assert status["indexed_block_count"] == 1
    assert status["raw_pdf_exists"] is False
    assert status["page_images_ready"] is False
    assert status["needs_rebuild"] is True
