from __future__ import annotations

from typing import Optional

from src.index.chroma_text_index import ChromaTextIndex
from src.schema import DocumentMetadata, RetrievedBlock


class TextRetriever:
    def __init__(self, text_index: ChromaTextIndex) -> None:
        self.text_index = text_index

    def search(
        self,
        question: str,
        top_k: int,
        doc_id: Optional[str] = None,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> list[RetrievedBlock]:
        return self.text_index.search(
            query=question,
            top_k=top_k,
            doc_id=doc_id,
            metadata_filter=metadata_filter,
        )

    def keyword_search(
        self,
        question: str,
        top_k: int,
        doc_id: Optional[str] = None,
        page_ids: list[int] | None = None,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> list[RetrievedBlock]:
        return self.text_index.keyword_search(
            query=question,
            top_k=top_k,
            doc_id=doc_id,
            page_ids=page_ids,
            metadata_filter=metadata_filter,
        )

    def get_page_blocks(
        self,
        doc_id: str,
        page_id: int,
        limit: int | None = 5,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> list[RetrievedBlock]:
        return self.text_index.get_page_blocks(
            doc_id=doc_id,
            page_id=page_id,
            limit=limit,
            metadata_filter=metadata_filter,
        )
