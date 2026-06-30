from __future__ import annotations

from scripts.evaluate_rag import build_row, direct_query, metadata_filters_from_case


def test_metadata_filters_from_case_maps_business_fields() -> None:
    filters = metadata_filters_from_case({
        "product": "Milvus",
        "expected_doc_type": "deployment",
        "product_version": "v2.5",
        "permission_group": "tech_support",
        "unused": "ignored",
    })

    assert filters == {
        "product": "Milvus",
        "document_type": "deployment",
        "product_version": "v2.5",
        "permission_group": "tech_support",
    }


def test_build_row_keeps_milvus_case_metadata() -> None:
    case = {
        "doc_id": "milvus_hybrid_search",
        "question": "Milvus hybrid search 是什么？",
        "category": "search",
        "expected_any": ["hybrid search"],
        "expected_doc_type": "search",
    }
    response = {
        "answer": "hybrid search combines multiple retrieval paths [doc=milvus_hybrid_search][page=1]",
        "evidence": [
            {
                "page_id": 1,
                "evidence_text": "Milvus hybrid search combines dense and sparse vectors.",
            }
        ],
        "retrieved_pages": [],
        "retrieval_debug": {
            "retrieved_count": 1,
            "retrieved_page_count": 0,
            "hybrid": {},
            "answer_validation": {},
            "latency_sec": 0.1,
        },
    }

    row = build_row(case=case, response=response, mode="hybrid", latency_sec=0.2)

    assert row["category"] == "search"
    assert row["expected_doc_type"] == "search"
    assert row["expected_hit"] == 1
    assert row["answer_hit"] == 1


def test_direct_query_passes_metadata_filter() -> None:
    class DummyService:
        def __init__(self) -> None:
            self.metadata_filter = None

        def query(self, doc_id, question, top_k, mode, metadata_filter=None):
            from src.schema import QueryResponse

            self.metadata_filter = metadata_filter
            return QueryResponse(
                doc_id=doc_id,
                question=question,
                mode=mode,
                answer="ok",
                evidence=[],
                retrieved_blocks=[],
                retrieved_pages=[],
            )

    service = DummyService()
    response = direct_query(
        service=service,
        doc_id="milvus_hybrid_search",
        question="q",
        top_k=3,
        mode="text-rag",
        case={"expected_doc_type": "search"},
    )

    assert response["answer"] == "ok"
    assert service.metadata_filter == {"document_type": "search"}
