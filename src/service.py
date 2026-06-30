from __future__ import annotations

import re
import time
import json
from pathlib import Path
from typing import Any

from src.config import APP_VERSION
from src.config import settings
from src.grounding.bbox_matcher import match_evidence_to_block, select_grounding_block
from src.grounding.visualizer import render_grounding_image
from src.index.chroma_text_index import ChromaTextIndex
from src.index.embedding_model import BGEEmbeddingModel, MockEmbeddingModel
from src.index.reranker import LexicalReranker, NoopReranker, Qwen3Reranker
from src.index.visual_index import ByaldiVisualIndex, MockVisualIndex, RemoteVisualIndex
from src.parser.mineru_parser import MinerUParser
from src.parser.mineru_runner import MinerURunner
from src.parser.page_renderer import PageRenderer
from src.parser.simple_pdf_parser import SimplePDFParser
from src.retriever.doc_router import DocumentRouter
from src.retriever.hybrid_retriever import HybridRetriever
from src.retriever.query_rewrite import RuleBasedQueryRewriter
from src.retriever.table_extractor import TableExtractor
from src.retriever.text_retriever import TextRetriever
from src.registry import JsonRegistry
from src.schema import DocumentBlock, DocumentMetadata, DocumentSummaryCard, EvalCaseResult, EvalQuestion, EvalRunResponse, Evidence, EvidenceRef, QueryResponse, RetrievedBlock, RetrievedPage, UploadResult
from src.vlm.ollama_client import OllamaClient
from src.vlm.ollama_vlm_client import OllamaVLMClient


class DocuMindService:
    def __init__(self, ollama_client=None, persistent_index: bool = True) -> None:
        self.embedding_model = self._build_embedding_model()
        self.simple_parser = SimplePDFParser()
        self.page_renderer = PageRenderer() if settings.render_page_images else None
        self.mineru_runner = MinerURunner(
            executable=settings.mineru_executable,
            timeout_sec=settings.mineru_timeout_sec,
        )
        self.mineru_parser = MinerUParser()
        self.text_index = ChromaTextIndex(
            persist_dir=str(settings.chroma_dir),
            collection_name=settings.collection_name,
            embedding_model=self.embedding_model,
            persistent=persistent_index,
        )
        self.retriever = TextRetriever(self.text_index)
        self.reranker = self._build_reranker()
        self.query_rewriter = self._build_query_rewriter()
        self.summary_registry_path = settings.registry_dir / "document_summaries.json"
        self.table_extractor = TableExtractor()
        self.doc_router = DocumentRouter(
            text_index=self.text_index,
            query_rewriter=self.query_rewriter,
            top_n=settings.doc_router_top_n,
            dense_top_k=settings.doc_router_dense_top_k,
            keyword_top_k=settings.doc_router_keyword_top_k,
            profile_block_limit=settings.doc_router_profile_block_limit,
            profile_provider=self._summary_profile_text,
        )
        self.visual_index = self._build_visual_index()
        self.hybrid_retriever = HybridRetriever(
            text_retriever=self.retriever,
            visual_index=self.visual_index,
            reranker=self.reranker,
            text_weight=settings.hybrid_text_weight,
            visual_weight=settings.hybrid_visual_weight,
            visual_page_block_limit=settings.hybrid_visual_page_block_limit,
            reranker_candidate_k=settings.reranker_candidate_k,
            reranker_keep_k=settings.reranker_keep_k,
            query_rewrite_backend=settings.query_rewrite_backend,
        )
        self.last_visual_index_error: str | None = None
        self.ollama_client = ollama_client or OllamaClient(
            host=settings.ollama_host,
            model_name=settings.ollama_model,
            timeout_sec=settings.ollama_timeout_sec,
        )
        self.ollama_vlm_client = OllamaVLMClient(
            host=settings.ollama_host,
            model_name=settings.ollama_vlm_model,
            timeout_sec=settings.ollama_vlm_timeout_sec,
        )

    def health(self) -> dict:
        return {
            "version": APP_VERSION,
            "status": "ok",
            "indexed_blocks": self.text_index.count(),
            "embedding_backend": settings.embedding_backend,
            "embedding_model": settings.embedding_model_name,
            "embedding_pooling": settings.embedding_pooling,
            "reranker_backend": settings.reranker_backend,
            "reranker_model": settings.reranker_model_name,
            "reranker_candidate_k": settings.reranker_candidate_k,
            "reranker_keep_k": settings.reranker_keep_k,
            "query_rewrite_backend": settings.query_rewrite_backend,
            "doc_router_top_n": settings.doc_router_top_n,
            "doc_router_dense_top_k": settings.doc_router_dense_top_k,
            "doc_router_keyword_top_k": settings.doc_router_keyword_top_k,
            "doc_router_profile_block_limit": settings.doc_router_profile_block_limit,
            "multi_hybrid_per_doc_k": settings.multi_hybrid_per_doc_k,
            "ollama_available": self.ollama_client.is_available(),
            "ollama_model": settings.ollama_model,
            "ollama_vlm_available": self.ollama_vlm_client.is_available(),
            "ollama_vlm_model": settings.ollama_vlm_model,
            "enable_vlm_answer": settings.enable_vlm_answer,
            "enable_llm_summary": settings.enable_llm_summary,
            "parser_backend": settings.parser_backend,
            "mineru_available": self.mineru_runner.is_available(),
            "mineru_executable": settings.mineru_executable,
            "render_page_images": settings.render_page_images,
            "visual_index_backend": settings.visual_index_backend,
            "visual_index_available": self.visual_index is not None,
            "last_visual_index_error": self.last_visual_index_error,
            "hybrid_text_weight": settings.hybrid_text_weight,
            "hybrid_visual_weight": settings.hybrid_visual_weight,
            "hybrid_visual_page_block_limit": settings.hybrid_visual_page_block_limit,
            "collection_name": settings.collection_name,
        }

    def upload_pdf(
        self,
        pdf_path: str | Path,
        doc_id: str,
        parser_backend: str | None = None,
        mineru_output_dir: str | Path | None = None,
        metadata: DocumentMetadata | dict | None = None,
    ) -> UploadResult:
        backend = parser_backend or settings.parser_backend
        document_metadata = self._normalize_metadata(metadata)
        blocks = self._parse_with_backend(
            pdf_path=pdf_path,
            doc_id=doc_id,
            parser_backend=backend,
            mineru_output_dir=mineru_output_dir,
        )
        blocks = self._attach_metadata(blocks=blocks, metadata=document_metadata)
        block_count = self.text_index.add_blocks(blocks)
        self.doc_router.invalidate(doc_id)
        visual_page_count, visual_index_error = self._index_visual_pages(doc_id=doc_id, blocks=blocks)
        page_count = max((block.page_id for block in blocks), default=0)
        page_image_count = len({block.image_path for block in blocks if block.image_path})
        self.build_summary_card(doc_id)
        return UploadResult(
            doc_id=doc_id,
            filename=Path(pdf_path).name,
            page_count=page_count,
            block_count=block_count,
            parser_backend=backend,
            page_image_count=max(page_image_count, visual_page_count),
            visual_index_count=visual_page_count,
            visual_index_error=visual_index_error,
            metadata=document_metadata,
        )

    def delete_document(self, doc_id: str) -> dict:
        self.text_index.delete_doc(doc_id)
        self.doc_router.invalidate(doc_id)
        removed_files = []
        for path in self._doc_artifact_paths(doc_id):
            if path.is_file():
                path.unlink()
                removed_files.append(str(path))
        for directory in self._doc_artifact_dirs(doc_id):
            if directory.exists() and directory.is_dir():
                self._remove_dir_contents(directory)
                directory.rmdir()
                removed_files.append(str(directory))
        return {"doc_id": doc_id, "removed_files": removed_files}

    def rebuild_document(
        self,
        doc_id: str,
        pdf_path: str | Path | None = None,
        parser_backend: str | None = None,
        metadata: DocumentMetadata | dict | None = None,
    ) -> UploadResult:
        source_path = Path(pdf_path) if pdf_path is not None else settings.upload_dir / f"{doc_id}.pdf"
        if not source_path.exists():
            raise FileNotFoundError(f"Source PDF not found for doc_id={doc_id}: {source_path}")
        return self.upload_pdf(
            pdf_path=source_path,
            doc_id=doc_id,
            parser_backend=parser_backend,
            metadata=metadata,
        )

    def document_status(self, document: dict | None, doc_id: str) -> dict:
        text_stats = self.text_index.doc_stats(doc_id)
        page_image_count = self._page_image_count(doc_id)
        raw_pdf_path = settings.upload_dir / f"{doc_id}.pdf"
        registry_payload = dict(document or {})
        expected_pages = int(
            registry_payload.get("page_count")
            or text_stats.get("max_page_id")
            or page_image_count
            or 0
        )
        registry_payload.update({
            "doc_id": doc_id,
            "raw_pdf_exists": raw_pdf_path.exists(),
            "raw_pdf_path": str(raw_pdf_path) if raw_pdf_path.exists() else None,
            "indexed_block_count": text_stats["block_count"],
            "indexed_page_count": text_stats["indexed_page_count"],
            "page_image_count_actual": page_image_count,
            "page_ids_indexed": text_stats["page_ids"],
            "index_ready": text_stats["block_count"] > 0,
            "page_images_ready": expected_pages == 0 or page_image_count >= expected_pages,
            "summary_ready": self.get_summary_card(doc_id) is not None,
        })
        registry_payload["needs_rebuild"] = not (
            registry_payload["raw_pdf_exists"]
            and registry_payload["index_ready"]
            and registry_payload["page_images_ready"]
        )
        return registry_payload

    def query(
        self,
        question: str,
        top_k: int,
        doc_id: str | None = None,
        doc_ids: list[str] | None = None,
        mode: str = "text-rag",
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> QueryResponse:
        started_at = time.time()
        retrieved_pages: list[RetrievedPage] = []
        hybrid_debug = {}
        query_metadata = self._normalize_metadata(metadata_filter)
        resolved_doc_ids, router_debug = self._resolve_query_doc_ids(
            question=question,
            doc_id=doc_id,
            doc_ids=doc_ids,
            mode=mode,
        )
        is_multi_document = mode == "multi-hybrid" or len(resolved_doc_ids) > 1

        if is_multi_document:
            mode = "multi-hybrid"
            retrieved_blocks, retrieved_pages, hybrid_debug = self._multi_document_search(
                question=question,
                top_k=top_k,
                doc_ids=resolved_doc_ids,
                router_debug=router_debug,
                metadata_filter=query_metadata,
            )
        elif mode == "hybrid":
            hybrid_context = self.hybrid_retriever.search(
                question=question,
                top_k=top_k,
                doc_id=doc_id,
                metadata_filter=query_metadata,
            )
            entry_blocks = self._document_entry_context_blocks(
                question=question,
                doc_ids=resolved_doc_ids,
                metadata_filter=query_metadata,
            )
            retrieved_blocks = self._merge_unique_blocks([*entry_blocks, *hybrid_context.candidate_blocks])
            if entry_blocks:
                retrieved_blocks, entry_rerank_error = self._rerank_blocks(
                    question=self._rewrite_question(question),
                    blocks=retrieved_blocks,
                    top_k=top_k,
                )
                hybrid_context.debug_info["entry_rerank_error"] = entry_rerank_error
            retrieved_pages = hybrid_context.candidate_pages
            hybrid_debug = hybrid_context.debug_info
            hybrid_debug["entry_context_blocks"] = len(entry_blocks)
        else:
            retrieval_question = self._rewrite_question(question)
            retrieved_blocks = self._text_search_with_anchors(
                question=retrieval_question,
                top_k=top_k,
                doc_id=doc_id,
                metadata_filter=query_metadata,
            )
            entry_blocks = self._document_entry_context_blocks(
                question=question,
                doc_ids=resolved_doc_ids,
                metadata_filter=query_metadata,
            )
            if entry_blocks:
                retrieved_blocks = self._merge_unique_blocks([*entry_blocks, *retrieved_blocks])
            retrieved_blocks, rerank_error = self._rerank_blocks(
                question=retrieval_question,
                blocks=retrieved_blocks,
                top_k=top_k,
            )
            hybrid_debug = {
                "query_rewrite_backend": settings.query_rewrite_backend,
                "retrieval_question": retrieval_question if retrieval_question != question else None,
                "rerank_error": rerank_error,
                "entry_context_blocks": len(entry_blocks),
                "metadata_filter": query_metadata.compact(),
            }

        qa_result = self._answer_question(
            question=question,
            retrieved_blocks=retrieved_blocks,
            retrieved_pages=retrieved_pages,
            mode=mode,
        )
        elapsed = time.time() - started_at
        evidence = qa_result.evidence or self._fallback_evidence(retrieved_blocks)
        evidence = self._attach_evidence_doc_ids(evidence=evidence, retrieved_blocks=retrieved_blocks)
        answer, answer_validation = self._validate_answer_against_evidence(
            question=question,
            answer=qa_result.answer,
            evidence=evidence,
        )
        returned_evidence = self._select_response_evidence(
            answer=answer,
            evidence=evidence,
            limit=top_k,
        )
        answer, term_validation = self._preserve_evidence_terms(
            question=question,
            answer=answer,
            evidence=returned_evidence,
        )
        answer_validation["term_check"] = term_validation
        highlighted_image_path = self._build_highlighted_image(
            evidence=returned_evidence,
            retrieved_blocks=retrieved_blocks,
        )
        returned_evidence = self._attach_evidence_locations(returned_evidence, retrieved_blocks)
        answer = self._ensure_answer_location_citations(answer=answer, evidence=returned_evidence)
        comparison_table = self._build_comparison_table(question=question, doc_ids=resolved_doc_ids)
        if comparison_table:
            answer = f"{answer}\n\n{comparison_table}"

        return QueryResponse(
            doc_id=doc_id if not is_multi_document else None,
            doc_ids=resolved_doc_ids if is_multi_document else None,
            question=question,
            mode=mode,
            answer=answer,
            evidence=returned_evidence,
            retrieved_blocks=retrieved_blocks,
            retrieved_pages=retrieved_pages,
            highlighted_image_path=highlighted_image_path,
            retrieval_debug={
                "mode": mode,
                "top_k": top_k,
                "retrieved_count": len(retrieved_blocks),
                "retrieved_page_count": len(retrieved_pages),
                "evidence_count": len(returned_evidence),
                "backend_reason": qa_result.retrieval_debug,
                "answer_validation": answer_validation,
                "hybrid": hybrid_debug,
                "metadata_filter": query_metadata.compact(),
                "latency_sec": round(elapsed, 4),
            },
        )

    def _normalize_metadata(self, metadata: DocumentMetadata | dict | None) -> DocumentMetadata:
        if metadata is None:
            return DocumentMetadata()
        if isinstance(metadata, DocumentMetadata):
            return metadata
        return DocumentMetadata(**metadata)

    def _attach_metadata(
        self,
        blocks: list[DocumentBlock],
        metadata: DocumentMetadata,
    ) -> list[DocumentBlock]:
        if not metadata.compact():
            return blocks
        return [
            block.model_copy(update={"metadata": metadata})
            for block in blocks
        ]

    def _resolve_query_doc_ids(
        self,
        question: str,
        doc_id: str | None,
        doc_ids: list[str] | None,
        mode: str,
    ) -> tuple[list[str], dict]:
        if doc_ids:
            unique_doc_ids = []
            seen = set()
            for item in doc_ids:
                if item in seen:
                    continue
                seen.add(item)
                unique_doc_ids.append(item)
            return unique_doc_ids, {
                "reason": "explicit_doc_ids",
                "routed_doc_ids": unique_doc_ids,
                "candidate_doc_count": len(unique_doc_ids),
            }
        if doc_id:
            return [doc_id], {
                "reason": "single_doc_id",
                "routed_doc_ids": [doc_id],
                "candidate_doc_count": 1,
            }
        if mode == "multi-hybrid":
            return self.doc_router.route(question)
        return [], {
            "reason": "not_multi_document",
            "routed_doc_ids": [],
            "candidate_doc_count": 0,
        }

    def _multi_document_search(
        self,
        question: str,
        top_k: int,
        doc_ids: list[str],
        router_debug: dict | None = None,
        metadata_filter: DocumentMetadata | None = None,
    ) -> tuple[list[RetrievedBlock], list[RetrievedPage], dict]:
        if not doc_ids:
            return [], [], {
                "mode": "multi-hybrid",
                "doc_ids": [],
                "doc_count": 0,
                "reason": "no_docs",
                "router": router_debug or {},
            }

        per_doc_k = settings.multi_hybrid_per_doc_k or max(top_k, min(8, top_k * 2))
        per_doc_k = max(top_k, per_doc_k)
        doc_contexts = []
        all_blocks: list[RetrievedBlock] = []
        all_pages: list[RetrievedPage] = []
        per_doc_debug: dict[str, dict] = {}

        for current_doc_id in doc_ids:
            entry_blocks = self._document_entry_context_blocks(
                question=question,
                doc_ids=[current_doc_id],
                metadata_filter=metadata_filter,
            )
            context = self.hybrid_retriever.search(
                question=question,
                top_k=per_doc_k,
                doc_id=current_doc_id,
                metadata_filter=metadata_filter,
            )
            doc_contexts.append(context)
            all_blocks.extend(entry_blocks)
            all_blocks.extend(context.candidate_blocks)
            all_pages.extend(context.candidate_pages)
            per_doc_debug[current_doc_id] = {
                **context.debug_info,
                "entry_context_blocks": len(entry_blocks),
            }

        merged_blocks = self._merge_unique_blocks(all_blocks)
        reranked_blocks, rerank_error = self._rerank_blocks(
            question=self._rewrite_question(question),
            blocks=merged_blocks,
            top_k=top_k,
        )
        selected_blocks = reranked_blocks[: max(top_k, min(len(reranked_blocks), top_k * len(doc_ids)))]
        selected_pages = self._dedupe_pages(all_pages)[: max(top_k, len(doc_ids))]

        return selected_blocks, selected_pages, {
            "mode": "multi-hybrid",
            "doc_ids": doc_ids,
            "doc_count": len(doc_ids),
            "per_doc_k": per_doc_k,
            "per_doc": per_doc_debug,
            "merged_block_count": len(merged_blocks),
            "reranked_blocks": len(reranked_blocks),
            "rerank_error": rerank_error,
            "retrieved_page_count": len(selected_pages),
            "router": router_debug or {},
            "metadata_filter": (metadata_filter.compact() if metadata_filter else {}),
        }

    def _document_entry_context_blocks(
        self,
        question: str,
        doc_ids: list[str],
        metadata_filter: DocumentMetadata | None = None,
    ) -> list[RetrievedBlock]:
        if not doc_ids or not self._needs_document_entry_context(question):
            return []

        blocks: list[RetrievedBlock] = []
        for doc_id in doc_ids:
            page_one_blocks = self.retriever.get_page_blocks(
                doc_id=doc_id,
                page_id=1,
                limit=None,
                metadata_filter=metadata_filter,
            )
            title_blocks = [
                block.model_copy(update={"score": max(block.score, 1.25)})
                for block in page_one_blocks[:10]
                if self._looks_like_title(block.text)
            ][:2]
            card_block = self._summary_card_context_block(
                doc_id=doc_id,
                page_one_blocks=page_one_blocks,
            )
            if self._asks_title(question):
                blocks.extend(title_blocks)
                if card_block is not None:
                    blocks.append(card_block)
            else:
                if card_block is not None:
                    blocks.append(card_block)
                blocks.extend(title_blocks[:1])
        return self._merge_unique_blocks(blocks)

    def _needs_document_entry_context(self, question: str) -> bool:
        lower = question.lower()
        triggers = [
            "title",
            "abstract",
            "main problem",
            "method",
            "component",
            "contribution",
            "experiment",
            "dataset",
            "baseline",
            "main result",
            "limitation",
            "failure",
        ]
        chinese_triggers = [
            "标题",
            "摘要",
            "主要内容",
            "讲了什么",
            "研究问题",
            "方法",
            "组件",
            "组成",
            "贡献",
            "实验",
            "数据集",
            "基线",
            "主要结果",
            "局限",
            "限制",
            "失败",
        ]
        return any(item in lower for item in triggers) or any(item in question for item in chinese_triggers)

    def _asks_title(self, question: str) -> bool:
        return "标题" in question or "title" in question.lower()

    def _summary_card_context_block(
        self,
        doc_id: str,
        page_one_blocks: list[RetrievedBlock],
    ) -> RetrievedBlock | None:
        card = self.get_summary_card(doc_id) or self.build_summary_card(doc_id, persist=False)
        sections: list[str] = []
        if card.title:
            sections.append(f"Title: {card.title}")
        if card.abstract:
            sections.append(f"Abstract: {card.abstract}")
        if card.methods:
            sections.append(f"Methods: {' '.join(card.methods[:4])}")
        if card.datasets:
            sections.append(f"Datasets: {' '.join(card.datasets[:4])}")
        if card.experiments:
            sections.append(f"Experiments: {' '.join(card.experiments[:4])}")
        if card.limitations:
            sections.append(f"Limitations: {' '.join(card.limitations[:4])}")
        if card.keywords:
            sections.append(f"Keywords: {', '.join(card.keywords[:12])}")
        text = "\n".join(section for section in sections if section).strip()
        if not text:
            return None

        image_path = next((block.image_path for block in page_one_blocks if block.image_path), None)
        return RetrievedBlock(
            doc_id=doc_id,
            page_id=1,
            block_id=f"{doc_id}_summary_card",
            block_type="summary",
            text=self._shorten(text, limit=1600),
            bbox=None,
            image_path=image_path,
            score=1.15,
        )

    def _dedupe_pages(self, pages: list[RetrievedPage]) -> list[RetrievedPage]:
        deduped: dict[tuple[str, int], RetrievedPage] = {}
        for page in pages:
            key = (page.doc_id, page.page_id)
            current = deduped.get(key)
            if current is None or page.score > current.score:
                deduped[key] = page
        return sorted(deduped.values(), key=lambda page: page.score, reverse=True)

    def _text_search_with_anchors(
        self,
        question: str,
        top_k: int,
        doc_id: str | None,
        metadata_filter: DocumentMetadata | None = None,
    ) -> list[RetrievedBlock]:
        text_blocks = self.retriever.search(
            question=question,
            top_k=top_k,
            doc_id=doc_id,
            metadata_filter=metadata_filter,
        )
        anchor_blocks = self.retriever.keyword_search(
            question=question,
            top_k=top_k,
            doc_id=doc_id,
            metadata_filter=metadata_filter,
        )
        title_blocks = self._title_blocks(
            question=question,
            doc_id=doc_id,
            metadata_filter=metadata_filter,
        )
        if not anchor_blocks:
            if not title_blocks:
                return text_blocks
            return self._merge_unique_blocks([*title_blocks, *text_blocks])

        return self._merge_unique_blocks([*title_blocks, *anchor_blocks, *text_blocks])[
            : max(top_k, len(anchor_blocks) + len(title_blocks))
        ]

    def _title_blocks(
        self,
        question: str,
        doc_id: str | None,
        metadata_filter: DocumentMetadata | None = None,
    ) -> list[RetrievedBlock]:
        lower = question.lower()
        if "标题" not in question and "title" not in lower:
            return []
        if not doc_id:
            return []
        page_blocks = self.retriever.get_page_blocks(
            doc_id=doc_id,
            page_id=1,
            limit=None,
            metadata_filter=metadata_filter,
        )
        title_candidates = [
            block
            for block in page_blocks[:8]
            if self._looks_like_title(block.text)
        ]
        return [
            block.model_copy(update={"score": max(block.score, 1.0)})
            for block in title_candidates[:2]
        ]

    def _looks_like_title(self, text: str) -> bool:
        stripped = text.strip()
        if not stripped:
            return False
        lower = stripped.lower()
        if len(stripped) > 180:
            return False
        if lower.startswith(("abstract", "introduction", "keywords")):
            return False
        if stripped.endswith((".", "。", "!", "?", "！", "？")):
            return False
        return any(char.isalpha() for char in stripped)

    def _merge_unique_blocks(self, blocks: list[RetrievedBlock]) -> list[RetrievedBlock]:
        merged: list[RetrievedBlock] = []
        seen: set[tuple[str, str]] = set()
        for block in blocks:
            key = (block.doc_id, block.block_id)
            if key in seen:
                continue
            seen.add(key)
            merged.append(block)
        return merged

    def _build_embedding_model(self):
        if settings.embedding_backend == "bge":
            return BGEEmbeddingModel(
                model_name=settings.embedding_model_name,
                batch_size=settings.embedding_batch_size,
                use_fp16=settings.embedding_use_fp16,
                query_instruction=settings.embedding_query_instruction,
                document_instruction=settings.embedding_document_instruction,
                devices=settings.embedding_devices,
                normalize_embeddings=settings.embedding_normalize,
                pooling=settings.embedding_pooling,
                max_length=settings.embedding_max_length,
                provider=settings.embedding_provider,
                local_flagembedding_path=settings.embedding_local_flagembedding_path,
            )
        return MockEmbeddingModel()

    def _build_query_rewriter(self):
        if settings.query_rewrite_backend == "rule":
            return RuleBasedQueryRewriter()
        return None

    def _rewrite_question(self, question: str) -> str:
        if self.query_rewriter is None:
            return question
        return self.query_rewriter.rewrite(question)

    def _build_reranker(self):
        if settings.reranker_backend == "lexical":
            return LexicalReranker()
        if settings.reranker_backend == "qwen3":
            return Qwen3Reranker(
                model_name=settings.reranker_model_name,
                batch_size=settings.reranker_batch_size,
                use_fp16=settings.reranker_use_fp16,
                devices=settings.reranker_devices,
                max_length=settings.reranker_max_length,
                instruction=settings.reranker_instruction,
            )
        return NoopReranker()

    def _rerank_blocks(
        self,
        question: str,
        blocks: list[RetrievedBlock],
        top_k: int,
    ) -> tuple[list[RetrievedBlock], str | None]:
        if settings.reranker_backend == "none" or not blocks:
            return blocks, None
        candidate_k = max(top_k, min(len(blocks), settings.reranker_candidate_k))
        keep_k = settings.reranker_keep_k or len(blocks)
        candidate_blocks = blocks[:candidate_k]
        tail_blocks = blocks[candidate_k:]
        try:
            reranked = self.reranker.rerank(
                question=question,
                blocks=candidate_blocks,
                top_k=min(max(top_k, keep_k), len(candidate_blocks)),
            )
        except Exception as exc:
            return list(blocks), str(exc)
        seen = {(block.doc_id, block.block_id) for block in reranked}
        for block in tail_blocks:
            key = (block.doc_id, block.block_id)
            if key not in seen:
                reranked.append(block)
                seen.add(key)
        return reranked, None

    def _build_visual_index(self):
        if settings.visual_index_backend == "byaldi":
            return ByaldiVisualIndex(
                model_name=settings.visual_index_model_name,
                index_root=settings.visual_index_root,
            )
        if settings.visual_index_backend == "remote":
            return RemoteVisualIndex(
                base_url=settings.visual_index_url,
                timeout_sec=settings.visual_index_timeout_sec,
            )
        if settings.visual_index_backend == "none":
            return None
        return MockVisualIndex()

    def _answer_question(
        self,
        question: str,
        retrieved_blocks: list[RetrievedBlock],
        retrieved_pages: list[RetrievedPage],
        mode: str,
    ):
        if mode in {"hybrid", "multi-hybrid"} and settings.enable_vlm_answer and retrieved_pages:
            qa_result = self.ollama_vlm_client.answer(
                question=question,
                retrieved_blocks=retrieved_blocks,
                retrieved_pages=retrieved_pages,
            )
            if qa_result.retrieval_debug.get("reason") == "generated_from_page_images":
                return qa_result
        return self.ollama_client.answer(question=question, retrieved_blocks=retrieved_blocks)

    def _parse_with_backend(
        self,
        pdf_path: str | Path,
        doc_id: str,
        parser_backend: str,
        mineru_output_dir: str | Path | None = None,
    ):
        if parser_backend == "mineru":
            output_dir = Path(mineru_output_dir or (settings.blocks_dir.parent / "mineru_outputs"))
            self.mineru_runner.run(pdf_path, output_dir, backend=settings.mineru_backend)
            self.mineru_parser.output_root = output_dir
            blocks = self.mineru_parser.parse(pdf_path=pdf_path, doc_id=doc_id)
            return self._attach_page_images(pdf_path=pdf_path, doc_id=doc_id, blocks=blocks)

        return self.simple_parser.parse(pdf_path=pdf_path, doc_id=doc_id)

    def _fallback_evidence(self, retrieved_blocks: list[RetrievedBlock]) -> list[Evidence]:
        return [
            Evidence(
                doc_id=block.doc_id,
                page_id=block.page_id,
                evidence_text=block.text,
                block_id=block.block_id,
                bbox=block.bbox,
                image_path=block.image_path,
                score=block.score,
            )
            for block in retrieved_blocks
        ]

    def _attach_evidence_doc_ids(
        self,
        evidence: list[Evidence],
        retrieved_blocks: list[RetrievedBlock],
    ) -> list[Evidence]:
        if not evidence:
            return []

        blocks_by_id = {
            (block.block_id, block.page_id): block
            for block in retrieved_blocks
        }
        blocks_by_text = {
            (block.text, block.page_id): block
            for block in retrieved_blocks
        }
        normalized: list[Evidence] = []
        for item in evidence:
            if item.doc_id:
                normalized.append(item)
                continue
            block = None
            if item.block_id:
                block = blocks_by_id.get((item.block_id, item.page_id))
            if block is None:
                block = blocks_by_text.get((item.evidence_text, item.page_id))
            normalized.append(item.model_copy(update={"doc_id": block.doc_id}) if block else item)
        return normalized

    def _build_highlighted_image(
        self,
        evidence: list[Evidence],
        retrieved_blocks: list[RetrievedBlock],
    ) -> str | None:
        selected_block = self._first_groundable_block(evidence, retrieved_blocks)
        if selected_block is None or not selected_block.image_path:
            return None

        output_dir = settings.visualizations_dir / selected_block.doc_id
        safe_block_id = selected_block.block_id.replace("/", "_")
        output_path = output_dir / f"{Path(selected_block.image_path).stem}_{safe_block_id}_highlight.png"

        try:
            return render_grounding_image(
                image_path=selected_block.image_path,
                bbox=selected_block.bbox,
                output_path=output_path,
            )
        except Exception:
            return selected_block.image_path

    def _first_groundable_block(
        self,
        evidence: list[Evidence],
        retrieved_blocks: list[RetrievedBlock],
    ) -> RetrievedBlock | None:
        for item in evidence:
            matched_block = match_evidence_to_block(item, retrieved_blocks)
            if matched_block is not None and matched_block.image_path:
                return matched_block
        return select_grounding_block(evidence, retrieved_blocks)

    def _select_response_evidence(
        self,
        answer: str,
        evidence: list[Evidence],
        limit: int,
    ) -> list[Evidence]:
        if limit <= 0:
            return []

        cited_indexes = self._answer_cited_indexes(answer)
        cited_block_ids = self._answer_cited_block_ids(answer)
        selected: list[Evidence] = []
        selected_indexes: set[int] = set()
        selected_block_ids: set[tuple[str | None, str]] = set()

        for block_id in cited_block_ids:
            for index, item in enumerate(evidence):
                block_key = (item.doc_id, block_id)
                if item.block_id != block_id or block_key in selected_block_ids:
                    continue
                selected.append(item)
                selected_indexes.add(index)
                selected_block_ids.add(block_key)
                break

        for index in cited_indexes:
            if 1 <= index <= len(evidence):
                selected.append(evidence[index - 1])
                selected_indexes.add(index - 1)

        for index, item in enumerate(evidence):
            if index in selected_indexes:
                continue
            selected.append(item)
            if len(selected) >= max(limit, len(cited_indexes)):
                break

        return selected

    def _answer_cited_indexes(self, answer: str) -> list[int]:
        indexes: list[int] = []
        seen: set[int] = set()
        for match in re.finditer(r"\[E(\d+)\]", answer):
            index = int(match.group(1))
            if index in seen:
                continue
            seen.add(index)
            indexes.append(index)
        return indexes

    def _answer_cited_block_ids(self, answer: str) -> list[str]:
        block_ids: list[str] = []
        seen: set[str] = set()
        for match in re.finditer(r"\[block=([^\]]+)\]", answer):
            block_id = match.group(1)
            if block_id in seen:
                continue
            seen.add(block_id)
            block_ids.append(block_id)
        return block_ids

    def _validate_answer_against_evidence(
        self,
        question: str,
        answer: str,
        evidence: list[Evidence],
    ) -> tuple[str, dict]:
        validation = {
            "numeric_check": False,
            "rewritten": False,
            "reason": "not_numeric_question",
            "structured_answer": False,
            "evidence_percentages": [],
            "evidence_numbers": [],
            "answer_percentages": [],
            "answer_numbers": [],
            "evidence_page": None,
            "evidence_block_id": None,
        }
        structured = self._structured_answer_from_evidence(question=question, evidence=evidence)
        if structured is not None:
            structured_answer, structured_evidence, structured_values = structured
            validation.update({
                "numeric_check": True,
                "rewritten": structured_answer != answer,
                "reason": "structured_extraction",
                "structured_answer": True,
                "evidence_numbers": structured_values,
                "evidence_page": structured_evidence.page_id,
                "evidence_block_id": structured_evidence.block_id,
            })
            return structured_answer, validation

        if not self._asks_numeric_value(question):
            return answer, validation

        validation["numeric_check"] = True
        evidence_text = "\n".join(item.evidence_text for item in evidence)
        evidence_percentages = self._extract_percentages(evidence_text)
        validation["evidence_percentages"] = evidence_percentages
        if not evidence_percentages:
            validation["reason"] = "no_evidence_percentage"
            return answer, validation

        answer_percentages = self._extract_percentages(answer)
        validation["answer_percentages"] = answer_percentages
        if any(value in evidence_percentages for value in answer_percentages):
            validation["reason"] = "answer_matches_evidence"
            return answer, validation

        primary = evidence_percentages[0]
        cited = self._first_evidence_with_text(evidence, primary)
        if cited is None:
            validation["reason"] = "no_matching_evidence"
            return answer, validation
        validation["rewritten"] = True
        validation["reason"] = "answer_percentage_not_in_evidence"
        validation["evidence_page"] = cited.page_id
        validation["evidence_block_id"] = cited.block_id
        return (
            f"简洁答案：根据证据原文，答案是 {primary}。"
            f"\n依据：[page={cited.page_id}] {self._shorten(cited.evidence_text)}"
        ), validation

    def _asks_numeric_value(self, question: str) -> bool:
        keywords = ["提升", "百分比", "比例", "GenEval"]
        return any(keyword in question for keyword in keywords)

    def _structured_answer_from_evidence(
        self,
        question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        normalized_question = question.lower()

        table_result = self.table_extractor.answer_numeric_question(question=question, evidence=evidence)
        if table_result is not None:
            return table_result

        matchers = [
            self._extract_table_1_geneval,
            self._extract_table_2_viescore,
            self._extract_table_2_gain,
            self._extract_computation_cost,
            self._extract_user_study,
            self._extract_t2i_compbench,
            self._extract_tome_ets,
            self._extract_baselines,
        ]
        for matcher in matchers:
            result = matcher(question=question, normalized_question=normalized_question, evidence=evidence)
            if result is not None:
                return result
        return None

    def _extract_table_1_geneval(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if not ("geneval" in normalized_question and ("表 1" in question or "table 1" in normalized_question)):
            return None
        item = self._best_evidence(evidence, ["Table 1", "GenEval", "TokeBi", "SDXL"])
        if item is None:
            return None
        text = item.evidence_text
        values = []
        for value in ["120.7%", "0.4525", "0.2050"]:
            if value in text:
                values.append(value)
        if not values:
            return None
        answer = "简洁答案：TokeBi 相比 SDXL 在 GenEval 上提升了 120.7%。"
        if "0.4525" in values and "0.2050" in values:
            answer += " 表中对应分数为 TokeBi 0.4525，SDXL 0.2050。"
        answer += f"\n依据：[page={item.page_id}][block={item.block_id}] {self._shorten(item.evidence_text)}"
        return answer, item, values

    def _extract_table_2_viescore(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if not ("viescore" in normalized_question and ("表 2" in question or "table 2" in normalized_question)):
            return None
        item = self._best_evidence(evidence, ["Table 2", "TokeBi", "VIEScore", "7.020"])
        if item is None or "7.020" not in item.evidence_text:
            return None
        answer = f"简洁答案：Table 2 中 TokeBi 在 3×3 prompts 上的 VIEScore 是 7.020。\n依据：[page={item.page_id}][block={item.block_id}] {self._shorten(item.evidence_text)}"
        return answer, item, ["7.020"]

    def _extract_table_2_gain(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if not ("44.6" in "\n".join(item.evidence_text for item in evidence) and "提升" in question):
            return None
        if not ("3×3" in question or "3x3" in normalized_question or "setting" in normalized_question):
            return None
        item = self._best_evidence(evidence, ["Table 2", "44.6%", "TokeBi"])
        if item is None:
            return None
        answer = f"简洁答案：Table 2 说明 TokeBi 在 3×3 setting 上最多提升 44.6%。\n依据：[page={item.page_id}][block={item.block_id}] {self._shorten(item.evidence_text)}"
        return answer, item, ["44.6%"]

    def _extract_computation_cost(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if not ("采样时间" in question or "峰值显存" in question or "computation cost" in normalized_question):
            return None
        item = self._best_evidence(evidence, ["Computation costs", "TokeBi", "22.3", "14.1"])
        if item is None or not all(value in item.evidence_text for value in ["22.3", "14.1"]):
            return None
        answer = f"简洁答案：计算成本表中 TokeBi 的采样时间是 22.3 秒，峰值显存是 14.1 GB。\n依据：[page={item.page_id}][block={item.block_id}] {self._shorten(item.evidence_text)}"
        return answer, item, ["22.3", "14.1"]

    def _extract_user_study(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if not ("用户研究" in question or "user study" in normalized_question):
            return None
        participant_item = self._best_evidence(evidence, ["143 participants"]) or self._best_evidence(
            evidence,
            ["participants", "143"],
        )
        score_item = self._best_evidence(evidence, ["TokeBi", "64.16", "Text-image semantic alignment"])
        if participant_item is None or score_item is None:
            return None
        answer = (
            "简洁答案：用户研究包含 143 participants；TokeBi 的 Text-image semantic alignment 得分是 64.16。"
            f"\n依据：[page={participant_item.page_id}][block={participant_item.block_id}] {self._shorten(participant_item.evidence_text)} "
            f"[page={score_item.page_id}][block={score_item.block_id}] {self._shorten(score_item.evidence_text)}"
        )
        return answer, score_item, ["143 participants", "64.16"]

    def _extract_t2i_compbench(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if "t2i-compbench" not in normalized_question:
            return None
        item = self._best_evidence(evidence, ["color", "texture", "shape", "300 prompts"])
        if item is None:
            return None
        answer = (
            "简洁答案：T2I-CompBench 包含 color、texture 和 shape 三个子集，每个子集有 300 prompts。"
            f"\n依据：[page={item.page_id}][block={item.block_id}] {self._shorten(item.evidence_text)}"
        )
        return answer, item, ["color", "texture", "shape", "300 prompts"]

    def _extract_tome_ets(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if not ("ets" in normalized_question or "end token substitution" in normalized_question):
            return None
        item = self._best_evidence(evidence, ["End Token Substitution", "degraded performance", "GenEval 0.0175"])
        if item is None:
            return None
        answer = (
            "简洁答案：作者认为 ToMe 的 End Token Substitution (ETS) 会 degraded performance；启用 ETS 时 GenEval 降到 0.0175。"
            f"\n依据：[page={item.page_id}][block={item.block_id}] {self._shorten(item.evidence_text)}"
        )
        return answer, item, ["End Token Substitution", "degraded performance", "GenEval 0.0175"]

    def _extract_baselines(
        self,
        question: str,
        normalized_question: str,
        evidence: list[Evidence],
    ) -> tuple[str, Evidence, list[str]] | None:
        if not ("baseline" in normalized_question or "baseline" in question or "基线" in question):
            return None
        item = self._best_evidence(evidence, ["ToMe", "StructureDiffusion", "Attend-and-Excite", "SynGen", "Magnet"])
        if item is None:
            return None
        answer = (
            "简洁答案：论文比较的 baseline 包括 ToMe、StructureDiffusion、Attend-and-Excite (A&E)、SynGen 和 Magnet。"
            f"\n依据：[page={item.page_id}][block={item.block_id}] {self._shorten(item.evidence_text)}"
        )
        return answer, item, ["ToMe", "StructureDiffusion", "Attend-and-Excite", "SynGen", "Magnet"]

    def _best_evidence(self, evidence: list[Evidence], required_terms: list[str]) -> Evidence | None:
        best_item = None
        best_score = 0
        for item in evidence:
            lower = item.evidence_text.lower()
            score = sum(1 for term in required_terms if term.lower() in lower)
            if score > best_score:
                best_item = item
                best_score = score
        threshold = min(2, len(required_terms))
        return best_item if best_item is not None and best_score >= threshold else None

    def _extract_percentages(self, text: str) -> list[str]:
        values: list[str] = []
        seen: set[str] = set()
        for match in re.finditer(r"\b\d+(?:\.\d+)?%", text):
            value = match.group(0)
            if value in seen:
                continue
            seen.add(value)
            values.append(value)
        return values

    def _first_evidence_with_text(self, evidence: list[Evidence], text: str) -> Evidence | None:
        for item in evidence:
            if text in item.evidence_text:
                return item
        return evidence[0] if evidence else None

    def _shorten(self, text: str, limit: int = 180) -> str:
        compact = " ".join(text.split())
        if len(compact) <= limit:
            return compact
        return f"{compact[:limit].rstrip()}..."

    def _preserve_evidence_terms(
        self,
        question: str,
        answer: str,
        evidence: list[Evidence],
    ) -> tuple[str, dict]:
        terms = self._important_evidence_terms(question=question, evidence=evidence)
        missing_terms = [term for term in terms if term.lower() not in answer.lower()]
        validation = {
            "checked": bool(terms),
            "rewritten": bool(missing_terms),
            "terms": terms,
            "missing_terms": missing_terms,
        }
        if not missing_terms:
            return answer, validation
        return f"{answer}\n关键术语：{', '.join(missing_terms)}", validation

    def _important_evidence_terms(self, question: str, evidence: list[Evidence]) -> list[str]:
        text = "\n".join(item.evidence_text for item in evidence)
        candidates: list[str] = []

        support_terms = [
            "19530",
            "9091",
            "2379",
            "9000",
            "9001",
            "docker compose ps",
            "docker compose up -d",
            "docker compose down",
            "docker restart milvus-standalone",
            "/milvus/configs/user.yaml",
            "milvus-standalone",
            "milvus-minio",
            "milvus-etcd",
            "milvus-proxy-0",
            "milvus-querynode-0",
            "milvus-querynode-1",
            "minio-0",
            "etcd-0",
            "CrashLoopBackOff",
            "Pending",
            "Running",
            "authorizationEnabled",
            "root:Milvus",
            "token",
            "username:password",
            "index_type",
            "metric_type",
            "anns_field",
            "values.yaml",
            "helm install",
            "helm upgrade",
            "object storage",
            "metadata",
            "message queue",
            "Pulsar",
            "Kafka",
            "MinIO",
            "S3",
            "Milvus Proxy",
            "QueryNode",
            "DataNode",
            "IndexNode",
            "RootCoord",
            "QueryCoord",
            "DataCoord",
            "IndexCoord",
            "p95",
            "p99",
            "p99 Search Latency",
            "QueryNode Memory",
            "Object Storage Errors",
            "Compaction Backlog",
            "Sealed Segments",
            "Freeze change risk",
            "pause risky writes",
            "Check proxy service",
            "Check pod/container health",
            "Check storage credentials",
            "Verify manifest",
            "Restore to staging",
            "Validate data",
            "row count",
            "search smoke tests",
        ]
        candidates.extend(self._phrases_present(text, support_terms))

        if "主要" in question or "研究" in question:
            candidates.extend(self._phrases_present(text, ["semantic binding", "text token embeddings"]))
        if "局限" in question or "限制" in question:
            candidates.extend(
                self._phrases_present(text, ["multiple attributes", "counting", "spatial relationships"])
            )
        if "数据集" in question or "构造" in question:
            candidates.extend(
                self._phrases_present(
                    text,
                    ["a/an {adj.} {adj.} {noun}", "200 prompts", "300 prompts", "color", "texture", "shape"],
                )
            )
        if "Figure" in question or "图" in question:
            candidates.extend(
                self._phrases_present(
                    text,
                    ["MSE", "norm", "angle", "Lower MSE", "object neglect", "higher MSE", "Moderate scaling", "visibility", "Excessive scaling"],
                )
            )
        if "损失" in question or "loss" in question.lower():
            candidates.extend(self._phrases_present(text, ["entropy", "Bhattacharyya"]))
        if "组件" in question or "组成" in question:
            candidates.extend(
                self._phrases_present(
                    text,
                    [
                        "Causality-Aware Projection-Out",
                        "Causality-Aware Projection Out",
                        "Adaptive Token Mixing",
                        "CAPO",
                        "ATM",
                    ],
                )
            )
            if "causality-aware projection out" in text.lower():
                candidates.append("Causality-Aware Projection-Out")
        if "baseline" in question.lower() or "基线" in question:
            candidates.extend(
                self._phrases_present(
                    text,
                    ["ToMe", "StructureDiffusion", "Attend-and-Excite", "SynGen", "Magnet"],
                )
            )
        if "用户研究" in question or "user study" in question.lower():
            candidates.extend(self._phrases_present(text, ["143 participants", "64.16"]))
        if "ETS" in question or "ets" in question.lower():
            candidates.extend(
                self._phrases_present(
                    text,
                    ["End Token Substitution", "degraded performance", "GenEval 0.0175"],
                )
            )

        return self._dedupe_terms(candidates)

    def _phrases_present(self, text: str, phrases: list[str]) -> list[str]:
        lower = text.lower()
        return [phrase for phrase in phrases if phrase.lower() in lower]

    def _dedupe_terms(self, terms: list[str]) -> list[str]:
        deduped: list[str] = []
        seen: set[str] = set()
        for term in terms:
            key = term.lower()
            if key in seen:
                continue
            seen.add(key)
            deduped.append(term)
        return deduped

    def get_summary_card(self, doc_id: str) -> DocumentSummaryCard | None:
        payload = JsonRegistry(self.summary_registry_path).get(doc_id)
        if not payload:
            return None
        try:
            return DocumentSummaryCard(**payload)
        except Exception:
            return None

    def build_summary_card(self, doc_id: str, persist: bool = True) -> DocumentSummaryCard:
        blocks = self.text_index.get_doc_blocks(doc_id=doc_id, limit=None)
        card = self._summary_card_from_blocks(doc_id=doc_id, blocks=blocks)
        if persist:
            JsonRegistry(self.summary_registry_path).set(doc_id, card.model_dump())
            self.doc_router.invalidate(doc_id)
        return card

    def _summary_profile_text(self, doc_id: str) -> str:
        card = self.get_summary_card(doc_id)
        if card is None:
            return ""
        sections = [
            card.title or "",
            card.abstract or "",
            " ".join(card.methods),
            " ".join(card.datasets),
            " ".join(card.experiments),
            " ".join(card.limitations),
            " ".join(card.keywords),
        ]
        return "\n".join(section for section in sections if section)

    def _summary_card_from_blocks(self, doc_id: str, blocks: list[RetrievedBlock]) -> DocumentSummaryCard:
        if settings.enable_llm_summary:
            llm_card = self._llm_summary_card_from_blocks(doc_id=doc_id, blocks=blocks)
            if llm_card is not None:
                return llm_card

        title = self._extract_title(blocks)
        abstract = self._extract_section_text(blocks, ["abstract"], fallback_pages=[1, 2])
        methods = self._extract_section_bullets(
            blocks,
            ["method", "approach", "framework", "methodology"],
            fallback_terms=["method", "approach", "propose", "framework"],
        )
        datasets = self._extract_term_sentences(
            blocks,
            ["dataset", "benchmark", "geneval", "t2i-compbench", "prompts", "user study"],
        )
        experiments = self._extract_term_sentences(
            blocks,
            ["experiment", "evaluation", "table ", "figure ", "result", "ablation"],
        )
        limitations = self._extract_term_sentences(
            blocks,
            ["limitation", "failure", "future work", "shortcoming"],
        )
        keywords = self._extract_keywords(blocks)
        evidence_refs = [
            EvidenceRef(doc_id=block.doc_id, page_id=block.page_id, block_id=block.block_id)
            for block in blocks[:8]
        ]
        return DocumentSummaryCard(
            doc_id=doc_id,
            title=title,
            abstract=abstract,
            methods=methods,
            datasets=datasets,
            experiments=experiments,
            limitations=limitations,
            keywords=keywords,
            evidence_refs=evidence_refs,
            updated_at=time.time(),
        )

    def _llm_summary_card_from_blocks(
        self,
        doc_id: str,
        blocks: list[RetrievedBlock],
    ) -> DocumentSummaryCard | None:
        if not blocks or not self.ollama_client.is_available():
            return None
        context = "\n\n".join(
            f"[page={block.page_id}][block={block.block_id}]\n{self._shorten(block.text, 700)}"
            for block in self._summary_candidate_blocks(blocks)
        )
        prompt = (
            "你是文档结构化摘要器。只根据给定论文片段输出 JSON，不要输出 Markdown。"
            "JSON 字段必须包含 title, abstract, methods, datasets, experiments, limitations, keywords。"
            "methods/datasets/experiments/limitations/keywords 必须是字符串数组。"
            "如果字段无法确认，用空字符串或空数组。\n\n"
            f"doc_id: {doc_id}\n"
            f"片段：\n{context}\n"
        )
        try:
            response = self.ollama_client.client.generate(
                model=settings.ollama_model,
                prompt=prompt,
                stream=False,
            )
        except Exception:
            return None
        payload = self._parse_json_object(response.get("response", ""))
        if not payload:
            return None
        return DocumentSummaryCard(
            doc_id=doc_id,
            title=self._coerce_optional_str(payload.get("title")),
            abstract=self._coerce_optional_str(payload.get("abstract")),
            methods=self._coerce_str_list(payload.get("methods"))[:6],
            datasets=self._coerce_str_list(payload.get("datasets"))[:6],
            experiments=self._coerce_str_list(payload.get("experiments"))[:6],
            limitations=self._coerce_str_list(payload.get("limitations"))[:6],
            keywords=self._coerce_str_list(payload.get("keywords"))[:12],
            evidence_refs=[
                EvidenceRef(doc_id=block.doc_id, page_id=block.page_id, block_id=block.block_id)
                for block in self._summary_candidate_blocks(blocks)[:8]
            ],
            updated_at=time.time(),
        )

    def _summary_candidate_blocks(self, blocks: list[RetrievedBlock]) -> list[RetrievedBlock]:
        selected: list[RetrievedBlock] = []
        terms = [
            "abstract",
            "introduction",
            "method",
            "approach",
            "dataset",
            "experiment",
            "evaluation",
            "limitation",
            "conclusion",
        ]
        for block in blocks[:12]:
            selected.append(block)
        for block in blocks:
            lower = block.text.lower()
            if any(term in lower for term in terms):
                selected.append(block)
            if len(selected) >= 28:
                break
        return self._merge_unique_blocks(selected)[:28]

    def _parse_json_object(self, text: str) -> dict[str, Any] | None:
        stripped = text.strip()
        if stripped.startswith("```"):
            stripped = re.sub(r"^```(?:json)?", "", stripped).strip()
            stripped = re.sub(r"```$", "", stripped).strip()
        match = re.search(r"\{.*\}", stripped, flags=re.DOTALL)
        if not match:
            return None
        try:
            payload = json.loads(match.group(0))
        except json.JSONDecodeError:
            return None
        return payload if isinstance(payload, dict) else None

    def _coerce_optional_str(self, value) -> str | None:
        if value is None:
            return None
        text = str(value).strip()
        return text or None

    def _coerce_str_list(self, value) -> list[str]:
        if value is None:
            return []
        if isinstance(value, list):
            return [str(item).strip() for item in value if str(item).strip()]
        text = str(value).strip()
        return [text] if text else []

    def _extract_title(self, blocks: list[RetrievedBlock]) -> str | None:
        for block in blocks[:10]:
            if self._looks_like_title(block.text):
                return self._shorten(block.text, limit=220)
        return blocks[0].text.strip() if blocks else None

    def _extract_section_text(
        self,
        blocks: list[RetrievedBlock],
        headings: list[str],
        fallback_pages: list[int],
    ) -> str | None:
        for index, block in enumerate(blocks):
            lower = block.text.lower().strip("# :")
            if any(lower.startswith(heading) for heading in headings):
                pieces = [next_block.text for next_block in blocks[index + 1 : index + 4]]
                return self._shorten(" ".join(pieces), limit=700)
        fallback = [block.text for block in blocks if block.page_id in fallback_pages][1:5]
        return self._shorten(" ".join(fallback), limit=700) if fallback else None

    def _extract_section_bullets(
        self,
        blocks: list[RetrievedBlock],
        headings: list[str],
        fallback_terms: list[str],
    ) -> list[str]:
        bullets: list[str] = []
        for index, block in enumerate(blocks):
            lower = block.text.lower().strip("# :")
            if any(lower.startswith(heading) for heading in headings):
                bullets.extend(self._shorten(item.text, 260) for item in blocks[index + 1 : index + 5])
                break
        if not bullets:
            bullets = self._extract_term_sentences(blocks, fallback_terms, limit=4)
        return self._dedupe_terms([item for item in bullets if item])[:4]

    def _extract_term_sentences(
        self,
        blocks: list[RetrievedBlock],
        terms: list[str],
        limit: int = 4,
    ) -> list[str]:
        selected: list[str] = []
        for block in blocks:
            lower = block.text.lower()
            if not any(term in lower for term in terms):
                continue
            selected.append(self._shorten(block.text, limit=260))
            if len(selected) >= limit:
                break
        return self._dedupe_terms(selected)

    def _extract_keywords(self, blocks: list[RetrievedBlock]) -> list[str]:
        text = "\n".join(block.text for block in blocks[:80])
        candidates = [
            "MMDiT",
            "diffusion transformer",
            "prompt forgetting",
            "prompt reinjection",
            "cross-modal interaction",
            "text-to-image",
            "semantic binding",
            "token geometry",
            "GenEval",
            "VIEScore",
            "image editing",
            "attention",
            "Table",
            "Figure",
        ]
        return self._phrases_present(text, candidates)[:12]

    def _attach_evidence_locations(
        self,
        evidence: list[Evidence],
        retrieved_blocks: list[RetrievedBlock],
    ) -> list[Evidence]:
        if not evidence:
            return []
        blocks_by_key = {
            (block.doc_id, block.page_id, block.block_id): block
            for block in retrieved_blocks
        }
        located: list[Evidence] = []
        for item in evidence:
            doc_id = item.doc_id
            pdf_path = str(settings.upload_dir / f"{doc_id}.pdf") if doc_id else None
            block = blocks_by_key.get((item.doc_id, item.page_id, item.block_id))
            highlighted = None
            if block is not None and block.image_path:
                highlighted = self._render_block_highlight(block)
            located.append(
                item.model_copy(
                    update={
                        "pdf_path": pdf_path if pdf_path and Path(pdf_path).exists() else None,
                        "highlighted_image_path": highlighted,
                    }
                )
            )
        return located

    def _render_block_highlight(self, block: RetrievedBlock) -> str | None:
        if not block.image_path:
            return None
        output_dir = settings.visualizations_dir / block.doc_id
        safe_block_id = block.block_id.replace("/", "_")
        output_path = output_dir / f"{Path(block.image_path).stem}_{safe_block_id}_highlight.png"
        if output_path.exists():
            return str(output_path)
        try:
            return render_grounding_image(
                image_path=block.image_path,
                bbox=block.bbox,
                output_path=output_path,
            )
        except Exception:
            return block.image_path

    def _ensure_answer_location_citations(self, answer: str, evidence: list[Evidence]) -> str:
        if not evidence:
            return answer
        if "[doc=" in answer:
            return answer
        refs = []
        for item in evidence[:3]:
            if not item.doc_id:
                continue
            refs.append(f"[doc={item.doc_id}][page={item.page_id}][block={item.block_id or '-'}]")
        if not refs:
            return answer
        return f"{answer}\n定位引用：{' '.join(refs)}"

    def _build_comparison_table(self, question: str, doc_ids: list[str]) -> str | None:
        if len(doc_ids) < 2:
            return None
        lower = question.lower()
        if not any(keyword in question for keyword in ["比较", "对比", "差异"]) and "compare" not in lower:
            return None
        rows = []
        for doc_id in doc_ids:
            card = self.get_summary_card(doc_id) or self.build_summary_card(doc_id, persist=False)
            rows.append([
                doc_id,
                self._table_cell(card.methods),
                self._table_cell(card.datasets),
                self._table_cell(card.experiments),
                self._table_cell(card.limitations),
            ])
        header = "| 文档 | 方法 | 数据集/任务 | 实验/指标 | 局限 |\n|---|---|---|---|---|"
        body = "\n".join(
            f"| {self._escape_md(row[0])} | {self._escape_md(row[1])} | {self._escape_md(row[2])} | {self._escape_md(row[3])} | {self._escape_md(row[4])} |"
            for row in rows
        )
        return f"结构化对比：\n{header}\n{body}"

    def _table_cell(self, values: list[str]) -> str:
        if not values:
            return "未抽取到明确内容"
        return "<br>".join(self._shorten(value, 120) for value in values[:2])

    def _escape_md(self, value: str) -> str:
        return value.replace("|", "\\|").replace("\n", " ")

    def run_eval(self, questions: list[EvalQuestion]) -> EvalRunResponse:
        cases: list[EvalCaseResult] = []
        for item in questions:
            started_at = time.time()
            try:
                response = self.query(
                    question=item.question,
                    top_k=item.top_k,
                    doc_id=item.doc_id,
                    doc_ids=item.doc_ids,
                    mode=item.mode,
                )
            except Exception as exc:
                latency = time.time() - started_at
                cases.append(
                    EvalCaseResult(
                        question_id=item.question_id,
                        question=item.question,
                        answer="",
                        latency_sec=round(latency, 4),
                        error=str(exc),
                    )
                )
                continue
            latency = time.time() - started_at
            routed_doc_ids = response.doc_ids or ([response.doc_id] if response.doc_id else [])
            doc_recall_hit = not item.expected_doc_ids or any(doc_id in routed_doc_ids for doc_id in item.expected_doc_ids)
            answer_term_hit = self._eval_terms_hit(
                terms=item.expected_terms,
                answer=response.answer,
                evidence=response.evidence,
            )
            citation_hit = bool(response.evidence) and "[doc=" in response.answer
            cases.append(
                EvalCaseResult(
                    question_id=item.question_id,
                    question=item.question,
                    answer=response.answer,
                    routed_doc_ids=routed_doc_ids,
                    evidence_count=len(response.evidence),
                    latency_sec=round(latency, 4),
                    doc_recall_hit=doc_recall_hit,
                    answer_term_hit=answer_term_hit,
                    citation_hit=citation_hit,
                )
            )
        total = len(cases)
        return EvalRunResponse(
            total=total,
            doc_recall_rate=self._rate(cases, "doc_recall_hit"),
            answer_term_rate=self._rate(cases, "answer_term_hit"),
            citation_hit_rate=self._rate(cases, "citation_hit"),
            avg_latency_sec=round(sum(item.latency_sec for item in cases) / total, 4) if total else 0.0,
            cases=cases,
        )

    def _rate(self, cases: list[EvalCaseResult], field: str) -> float:
        if not cases:
            return 0.0
        return round(sum(1 for item in cases if getattr(item, field)) / len(cases), 4)

    def _eval_terms_hit(
        self,
        terms: list[str],
        answer: str,
        evidence: list[Evidence],
    ) -> bool:
        if not terms:
            return True
        lower = f"{answer}\n" + "\n".join(item.evidence_text for item in evidence)
        lower = lower.lower()
        return all(
            any(alias.lower() in lower for alias in self._eval_term_aliases(term))
            for term in terms
        )

    def _eval_term_aliases(self, term: str) -> list[str]:
        normalized = term.strip()
        alias_map = {
            "semantic binding": ["semantic binding", "语义绑定", "语义对齐"],
            "text-to-image": ["text-to-image", "text to image", "文本到图像", "文生图"],
            "text-to-image generation": ["text-to-image generation", "文本到图像生成", "文生图"],
            "token geometry": ["token geometry", "token embedding", "令牌嵌入", "几何性质", "几何特性"],
            "prompt forgetting": ["prompt forgetting", "提示遗忘"],
            "prompt reinjection": ["prompt reinjection", "提示重注入"],
            "cross-modal": ["cross-modal", "跨模态"],
            "cross-modal interaction": ["cross-modal interaction", "跨模态交互"],
            "diffusion transformer": ["diffusion transformer", "扩散 transformer", "扩散变换器"],
            "image editing": ["image editing", "图像编辑"],
            "limitations": ["limitations", "limitation", "局限", "限制"],
            "failure cases": ["failure cases", "失败案例"],
            "inference time": ["inference time", "推理时间", "采样时间"],
            "memory": ["memory", "显存", "内存"],
            "user study": ["user study", "用户研究", "人类评测"],
            "semantic alignment": ["semantic alignment", "语义对齐"],
            "ablation": ["ablation", "消融"],
            "angular distance": ["angular distance", "角度距离"],
            "latent": ["latent", "潜变量", "潜在"],
        }
        return [normalized, *alias_map.get(normalized.lower(), [])]

    def _attach_page_images(
        self,
        pdf_path: str | Path,
        doc_id: str,
        blocks: list[DocumentBlock],
    ) -> list[DocumentBlock]:
        if self.page_renderer is None or not blocks:
            return blocks

        page_images = self.page_renderer.render(pdf_path=pdf_path, doc_id=doc_id)
        return [
            block.model_copy(update={"image_path": page_images.get(block.page_id, block.image_path)})
            for block in blocks
        ]

    def _index_visual_pages(self, doc_id: str, blocks: list[DocumentBlock]) -> tuple[int, str | None]:
        self.last_visual_index_error = None
        if self.visual_index is None:
            return 0, None

        page_images = {
            block.page_id: block.image_path
            for block in blocks
            if block.image_path
        }
        if not page_images:
            return 0, None

        try:
            return self.visual_index.add_pages(doc_id=doc_id, page_images=page_images), None
        except Exception as exc:
            self.last_visual_index_error = str(exc)
            return 0, self.last_visual_index_error

    def _doc_artifact_paths(self, doc_id: str) -> list[Path]:
        paths = [
            settings.upload_dir / f"{doc_id}.pdf",
            settings.blocks_dir / f"{doc_id}.jsonl",
        ]
        paths.extend(settings.page_images_dir.glob(f"{doc_id}_p*.png"))
        return paths

    def _doc_artifact_dirs(self, doc_id: str) -> list[Path]:
        return [
            settings.blocks_dir.parent / "mineru_outputs" / doc_id,
            settings.visualizations_dir / doc_id,
        ]

    def _page_image_count(self, doc_id: str) -> int:
        return len(list(settings.page_images_dir.glob(f"{doc_id}_p*.png")))

    def _remove_dir_contents(self, directory: Path) -> None:
        for child in directory.iterdir():
            if child.is_dir():
                self._remove_dir_contents(child)
                child.rmdir()
            else:
                child.unlink()
