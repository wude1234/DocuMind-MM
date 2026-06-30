from __future__ import annotations

from src.index.chroma_text_index import ChromaTextIndex
from src.index.embedding_model import MockEmbeddingModel
from src.retriever.doc_router import DocumentRouter
from src.retriever.query_rewrite import RuleBasedQueryRewriter
from src.schema import DocumentBlock


def test_document_router_prefers_relevant_document_from_profiles_and_keywords() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_doc_router",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )
    index.add_blocks([
        DocumentBlock(
            doc_id="mmdit_blocks",
            page_id=1,
            block_id="title",
            text="Unraveling MMDiT Blocks Training-free Analysis and Enhancement of Text-conditioned Diffusion",
        ),
    ])
    index.add_blocks([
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
            text="This paper studies prompt forgetting and uses prompt reinjection for diffusion transformers.",
        ),
    ])

    router = DocumentRouter(
        text_index=index,
        query_rewriter=RuleBasedQueryRewriter(),
        top_n=1,
        dense_top_k=0,
        keyword_top_k=8,
        profile_block_limit=8,
    )

    doc_ids, debug = router.route("哪篇论文解决 prompt forgetting 提示遗忘？")

    assert doc_ids == ["prompt_reinjection"]
    assert debug["routed_doc_ids"] == ["prompt_reinjection"]
    assert debug["candidates"][0]["doc_id"] == "prompt_reinjection"


def test_document_router_caches_and_invalidates_doc_ids() -> None:
    index = ChromaTextIndex(
        persist_dir=None,
        collection_name="test_documind_doc_router_cache",
        embedding_model=MockEmbeddingModel(dim=8),
        persistent=False,
    )
    index.add_blocks([
        DocumentBlock(doc_id="doc_a", page_id=1, block_id="title", text="Alpha document"),
    ])

    router = DocumentRouter(text_index=index, top_n=5, dense_top_k=0, keyword_top_k=0)
    first_doc_ids, _ = router.route("alpha")
    index.add_blocks([
        DocumentBlock(doc_id="doc_b", page_id=1, block_id="title", text="Beta document"),
    ])
    cached_doc_ids, _ = router.route("beta")
    router.invalidate()
    refreshed_doc_ids, _ = router.route("beta")

    assert first_doc_ids == ["doc_a"]
    assert cached_doc_ids == ["doc_a"]
    assert refreshed_doc_ids == ["doc_b"]
