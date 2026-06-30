from __future__ import annotations

from src.index.chroma_text_index import ChromaTextIndex
from src.index.embedding_model import MockEmbeddingModel
from src.schema import DocumentBlock, DocumentMetadata


def test_chroma_text_index_preserves_bbox_and_image_path() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_metadata",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )
    block = DocumentBlock(
        doc_id="doc",
        page_id=1,
        block_id="block-1",
        text="教育经历 浙江大学 计算机",
        bbox=[1, 2, 3, 4],
        image_path="/tmp/doc_p1.png",
    )

    assert index.add_blocks([block]) == 1
    results = index.search("浙江大学", top_k=1, doc_id="doc")

    assert len(results) == 1
    assert results[0].block_id == "block-1"
    assert results[0].bbox == [1.0, 2.0, 3.0, 4.0]
    assert results[0].image_path == "/tmp/doc_p1.png"


def test_chroma_text_index_keyword_search_finds_table_anchors() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_keyword",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )
    blocks = [
        DocumentBlock(
            doc_id="doc",
            page_id=1,
            block_id="intro",
            text="This paragraph discusses unrelated background.",
        ),
        DocumentBlock(
            doc_id="doc",
            page_id=6,
            block_id="table-1",
            text="Table 1: TokeBi achieves 120.7% improvement in GenEval.",
        ),
    ]

    index.add_blocks(blocks)
    results = index.keyword_search("表 1 中 GenEval 提升多少？", top_k=2, doc_id="doc")

    assert results
    assert results[0].block_id == "table-1"


def test_chroma_text_index_reports_document_stats() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_doc_stats",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )
    blocks = [
        DocumentBlock(doc_id="doc", page_id=1, block_id="b1", text="page one"),
        DocumentBlock(doc_id="doc", page_id=3, block_id="b3", text="page three"),
        DocumentBlock(doc_id="other", page_id=2, block_id="b2", text="other doc"),
    ]

    index.add_blocks(blocks[:2])
    index.add_blocks([blocks[2]])

    stats = index.doc_stats("doc")

    assert stats["block_count"] == 2
    assert stats["indexed_page_count"] == 2
    assert stats["max_page_id"] == 3
    assert stats["page_ids"] == [1, 3]


def test_chroma_text_index_lists_doc_ids() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_doc_ids",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )

    index.add_blocks([
        DocumentBlock(doc_id="doc_b", page_id=1, block_id="b1", text="document b"),
    ])
    index.add_blocks([
        DocumentBlock(doc_id="doc_a", page_id=1, block_id="a1", text="document a"),
    ])

    assert index.doc_ids() == ["doc_a", "doc_b"]


def test_chroma_text_index_gets_doc_blocks_sorted_by_page() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_doc_blocks",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )

    index.add_blocks([
        DocumentBlock(doc_id="doc", page_id=2, block_id="b2", text="second page"),
        DocumentBlock(doc_id="doc", page_id=1, block_id="b1", text="first page"),
        DocumentBlock(doc_id="doc", page_id=3, block_id="b3", text="third page"),
    ])

    blocks = index.get_doc_blocks("doc")

    assert [block.block_id for block in blocks] == ["b1", "b2", "b3"]
    assert [block.page_id for block in index.get_doc_blocks("doc", limit=2)] == [1, 2]


def test_chroma_text_index_filters_by_document_metadata() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_business_metadata",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )
    blocks = [
        DocumentBlock(
            doc_id="deploy_doc",
            page_id=1,
            block_id="deploy",
            text="Milvus Docker Compose deployment uses etcd and minio.",
            metadata=DocumentMetadata(
                product="Milvus",
                document_type="deployment",
                product_version="v2.5",
            ),
        ),
        DocumentBlock(
            doc_id="search_doc",
            page_id=1,
            block_id="search",
            text="Milvus hybrid search combines dense and sparse vectors.",
            metadata=DocumentMetadata(
                product="Milvus",
                document_type="search",
                product_version="v2.5",
            ),
        ),
    ]

    index.add_blocks([blocks[0]])
    index.add_blocks([blocks[1]])

    deployment_results = index.search(
        "Milvus",
        top_k=5,
        metadata_filter=DocumentMetadata(document_type="deployment"),
    )
    search_results = index.keyword_search(
        "hybrid search",
        top_k=5,
        metadata_filter={"document_type": "search"},
    )
    no_results = index.search(
        "Milvus",
        top_k=5,
        metadata_filter=DocumentMetadata(product_version="v3.0"),
    )

    assert [block.block_id for block in deployment_results] == ["deploy"]
    assert deployment_results[0].metadata.document_type == "deployment"
    assert [block.block_id for block in search_results] == ["search"]
    assert search_results[0].metadata.document_type == "search"
    assert no_results == []
