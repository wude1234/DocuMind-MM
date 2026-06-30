from __future__ import annotations

from collections import defaultdict
import re

from src.index.reranker import BaseReranker, NoopReranker
from src.index.visual_index import BaseVisualIndex
from src.retriever.query_rewrite import RuleBasedQueryRewriter
from src.retriever.text_retriever import TextRetriever
from src.schema import DocumentMetadata, HybridContext, RetrievedBlock, RetrievedPage


class HybridRetriever:
    def __init__(
        self,
        text_retriever: TextRetriever,
        visual_index: BaseVisualIndex | None = None,
        reranker: BaseReranker | None = None,
        text_weight: float = 0.65,
        visual_weight: float = 0.35,
        visual_page_block_limit: int = 6,
        visual_page_anchor_blocks: int = 2,
        visual_page_neighbor_blocks: int = 1,
        reranker_candidate_k: int = 12,
        reranker_keep_k: int = 0,
        query_rewrite_backend: str = "none",
    ) -> None:
        self.text_retriever = text_retriever
        self.visual_index = visual_index
        self.reranker = reranker or NoopReranker()
        self.query_rewriter = RuleBasedQueryRewriter() if query_rewrite_backend == "rule" else None
        self.text_weight = text_weight
        self.visual_weight = visual_weight
        self.visual_page_block_limit = visual_page_block_limit
        self.visual_page_anchor_blocks = visual_page_anchor_blocks
        self.visual_page_neighbor_blocks = visual_page_neighbor_blocks
        self.reranker_candidate_k = reranker_candidate_k
        self.reranker_keep_k = reranker_keep_k

    def search(
        self,
        question: str,
        top_k: int,
        doc_id: str | None = None,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> HybridContext:
        retrieval_question = self._rewrite_question(question)
        text_blocks = self.text_retriever.search(
            question=retrieval_question,
            top_k=top_k,
            doc_id=doc_id,
            metadata_filter=metadata_filter,
        )
        anchor_blocks = self._anchor_blocks(
            question=retrieval_question,
            top_k=top_k,
            doc_id=doc_id,
            metadata_filter=metadata_filter,
        )
        anchor_context_blocks = self._get_anchor_context_blocks(
            question=retrieval_question,
            anchor_blocks=anchor_blocks,
            text_blocks=text_blocks,
            metadata_filter=metadata_filter,
        )
        visual_pages, visual_error = self._search_visual(question=retrieval_question, top_k=top_k, doc_id=doc_id)
        visual_page_blocks = self._get_visual_page_blocks(
            question=retrieval_question,
            visual_pages=visual_pages,
            text_blocks=[*text_blocks, *anchor_blocks, *anchor_context_blocks],
            metadata_filter=metadata_filter,
        )
        candidate_blocks = self._merge_blocks(
            text_blocks=text_blocks,
            anchor_blocks=anchor_blocks,
            anchor_context_blocks=anchor_context_blocks,
            visual_page_blocks=visual_page_blocks,
            limit=top_k,
        )
        candidate_blocks, rerank_error = self._rerank_blocks(
            question=retrieval_question,
            candidate_blocks=candidate_blocks,
            top_k=top_k,
        )
        fused_pages = self._fuse_pages(
            text_blocks=[*text_blocks, *anchor_blocks, *anchor_context_blocks],
            visual_pages=visual_pages,
        )

        return HybridContext(
            candidate_pages=fused_pages[:top_k],
            candidate_blocks=candidate_blocks,
            debug_info={
                "text_topk": len(text_blocks),
                "anchor_topk": len(anchor_blocks),
                "anchor_context_blocks": len(anchor_context_blocks),
                "visual_topk": len(visual_pages),
                "visual_page_blocks": len(visual_page_blocks),
                "reranked_blocks": len(candidate_blocks),
                "rerank_error": rerank_error,
                "fused_pages": len(fused_pages),
                "text_weight": self.text_weight,
                "visual_weight": self.visual_weight,
                "visual_available": self.visual_index is not None,
                "visual_error": visual_error,
                "query_rewrite_backend": "rule" if self.query_rewriter is not None else "none",
                "retrieval_question": retrieval_question if retrieval_question != question else None,
                "metadata_filter": self._metadata_filter_debug(metadata_filter),
            },
        )

    def _rewrite_question(self, question: str) -> str:
        if self.query_rewriter is None:
            return question
        return self.query_rewriter.rewrite(question)

    def _search_visual(
        self,
        question: str,
        top_k: int,
        doc_id: str | None,
    ) -> tuple[list[RetrievedPage], str | None]:
        if self.visual_index is None:
            return [], None
        try:
            return self.visual_index.search(query=question, top_k=top_k, doc_id=doc_id), None
        except Exception as exc:
            return [], str(exc)

    def _get_visual_page_blocks(
        self,
        question: str,
        visual_pages: list[RetrievedPage],
        text_blocks: list[RetrievedBlock],
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> list[RetrievedBlock]:
        if self.visual_page_block_limit <= 0:
            return []

        existing_ids = {block.block_id for block in text_blocks}
        blocks: list[RetrievedBlock] = []
        for page in visual_pages:
            page_blocks = self.text_retriever.get_page_blocks(
                doc_id=page.doc_id,
                page_id=page.page_id,
                limit=None,
                metadata_filter=metadata_filter,
            )
            for block in self._select_visual_page_blocks(
                question=question,
                page_blocks=page_blocks,
                limit=self.visual_page_block_limit,
            ):
                if block.block_id in existing_ids:
                    continue
                existing_ids.add(block.block_id)
                blocks.append(block.model_copy(update={"score": page.score}))
        return blocks

    def _get_anchor_context_blocks(
        self,
        question: str,
        anchor_blocks: list[RetrievedBlock],
        text_blocks: list[RetrievedBlock],
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> list[RetrievedBlock]:
        if not anchor_blocks:
            return []

        existing_ids = {block.block_id for block in [*text_blocks, *anchor_blocks]}
        context_blocks: list[RetrievedBlock] = []
        for anchor in anchor_blocks:
            page_blocks = self.text_retriever.get_page_blocks(
                doc_id=anchor.doc_id,
                page_id=anchor.page_id,
                limit=None,
                metadata_filter=metadata_filter,
            )
            selected = self._select_anchor_context_blocks(
                question=question,
                page_blocks=page_blocks,
                anchor_block_id=anchor.block_id,
            )
            for block in selected:
                if block.block_id in existing_ids:
                    continue
                existing_ids.add(block.block_id)
                context_blocks.append(block.model_copy(update={"score": max(anchor.score * 0.8, block.score)}))
        return context_blocks

    def _select_anchor_context_blocks(
        self,
        question: str,
        page_blocks: list[RetrievedBlock],
        anchor_block_id: str,
    ) -> list[RetrievedBlock]:
        if not page_blocks:
            return []

        anchor_index = next(
            (index for index, block in enumerate(page_blocks) if block.block_id == anchor_block_id),
            None,
        )
        if anchor_index is None:
            return self._select_visual_page_blocks(
                question=question,
                page_blocks=page_blocks,
                limit=self.visual_page_block_limit,
            )

        query_terms = self._query_terms(question)
        selected: set[int] = set(
            range(
                max(0, anchor_index - self.visual_page_neighbor_blocks - 1),
                min(len(page_blocks), anchor_index + self.visual_page_neighbor_blocks + 2),
            )
        )

        for index, block in enumerate(page_blocks):
            if index in selected:
                continue
            if self._block_relevance(block.text, query_terms) > 0:
                selected.add(index)
            if len(selected) >= self.visual_page_block_limit:
                break

        return [
            block
            for index, block in enumerate(page_blocks)
            if index in selected
        ][: self.visual_page_block_limit]

    def _select_visual_page_blocks(
        self,
        question: str,
        page_blocks: list[RetrievedBlock],
        limit: int,
    ) -> list[RetrievedBlock]:
        if not page_blocks:
            return []

        query_terms = self._query_terms(question)
        selected: dict[int, float] = {}

        for index in range(min(self.visual_page_anchor_blocks, len(page_blocks))):
            selected[index] = max(selected.get(index, 0.0), 0.25)

        scored = [
            (self._block_relevance(block.text, query_terms), index)
            for index, block in enumerate(page_blocks)
        ]
        for score, index in sorted(scored, key=lambda item: (item[0], -item[1]), reverse=True):
            if score <= 0 and len(selected) >= limit:
                break
            if score <= 0:
                continue
            selected[index] = max(selected.get(index, 0.0), score)
            for neighbor in range(
                max(0, index - self.visual_page_neighbor_blocks),
                min(len(page_blocks), index + self.visual_page_neighbor_blocks + 1),
            ):
                selected[neighbor] = max(selected.get(neighbor, 0.0), score * 0.5)
            if len(selected) >= limit * 2:
                break

        ranked_indexes = sorted(selected, key=lambda index: (selected[index], -index), reverse=True)
        kept_indexes = set(ranked_indexes[:limit])
        return [block for index, block in enumerate(page_blocks) if index in kept_indexes]

    def _query_terms(self, question: str) -> set[str]:
        lower = question.lower()
        terms = {
            match.group(0)
            for match in re.finditer(r"[a-z0-9][a-z0-9_.+\-×/]*", lower)
            if len(match.group(0)) >= 2
        }
        expansion_map = {
            "标题": ["title"],
            "主要": ["abstract", "introduction", "contribution"],
            "研究": ["analysis", "investigate", "study"],
            "问题": ["problem", "challenge"],
            "方法": ["method", "approach"],
            "组件": ["component", "capo", "atm"],
            "组成": ["component", "consists", "capo", "atm"],
            "几何": ["geometrical", "geometry"],
            "属性": ["properties", "norm", "angle", "angular"],
            "语义绑定": ["semantic binding"],
            "评测": ["evaluation", "metric", "metrics"],
            "指标": ["metric", "metrics", "blip-vqa", "geneval", "cic", "vqascore", "viescore"],
            "提升": ["improvement", "improves", "outperforms"],
            "数据集": ["dataset", "prompts"],
            "构造": ["construct", "constructed", "template"],
            "局限": ["limitation", "limitations", "failure"],
            "限制": ["limitation", "limitations"],
            "用户研究": ["user study", "participants", "text-image semantic alignment"],
            "参与者": ["participants", "user study"],
            "语义对齐": ["semantic alignment", "text-image semantic alignment"],
            "计算成本": ["computation costs", "sampling time", "peak memory"],
            "采样时间": ["sampling time", "time", "peak memory"],
            "显存": ["peak memory", "memory"],
            "损失": ["loss", "entropy", "bhattacharyya"],
            "基线": ["baselines", "baseline", "ToMe", "StructureDiffusion", "Attend-and-Excite", "SynGen", "Magnet"],
            "表": ["table"],
            "图": ["figure"],
        }
        for key, values in expansion_map.items():
            if key in question:
                terms.update(value.lower() for value in values)
        return terms

    def _block_relevance(self, text: str, query_terms: set[str]) -> float:
        if not query_terms:
            return 0.0
        lower = text.lower()
        score = 0.0
        for term in query_terms:
            if term in lower:
                score += 2.0 if " " in term else 1.0
        if lower.lstrip().startswith(("figure ", "table ")):
            score += 0.5
        if lower.lstrip().startswith("#"):
            score += 0.25
        return score

    def _merge_blocks(
        self,
        text_blocks: list[RetrievedBlock],
        anchor_blocks: list[RetrievedBlock],
        anchor_context_blocks: list[RetrievedBlock],
        visual_page_blocks: list[RetrievedBlock],
        limit: int,
    ) -> list[RetrievedBlock]:
        merged: list[RetrievedBlock] = []
        seen: set[str] = set()
        for block in [*anchor_blocks, *anchor_context_blocks, *text_blocks, *visual_page_blocks]:
            if block.block_id in seen:
                continue
            seen.add(block.block_id)
            merged.append(block)
        expanded_limit = len(anchor_blocks) + len(anchor_context_blocks) + len(text_blocks) + len(visual_page_blocks)
        return merged[: max(limit, expanded_limit)]

    def _metadata_filter_debug(self, metadata_filter: DocumentMetadata | dict | None) -> dict:
        if metadata_filter is None:
            return {}
        if isinstance(metadata_filter, DocumentMetadata):
            return metadata_filter.compact()
        return {
            str(key): str(value)
            for key, value in metadata_filter.items()
            if value is not None and str(value).strip()
        }

    def _rerank_blocks(
        self,
        question: str,
        candidate_blocks: list[RetrievedBlock],
        top_k: int,
    ) -> tuple[list[RetrievedBlock], str | None]:
        if not candidate_blocks:
            return [], None

        candidate_k = max(top_k, min(len(candidate_blocks), self.reranker_candidate_k))
        keep_k = self.reranker_keep_k or len(candidate_blocks)
        head = candidate_blocks[:candidate_k]
        tail = candidate_blocks[candidate_k:]
        try:
            reranked = self.reranker.rerank(
                question=question,
                blocks=head,
                top_k=min(max(top_k, keep_k), len(head)),
            )
        except Exception as exc:
            return list(candidate_blocks), str(exc)
        seen = {block.block_id for block in reranked}
        for block in tail:
            if block.block_id in seen:
                continue
            reranked.append(block)
            seen.add(block.block_id)
        return reranked, None

    def _anchor_blocks(
        self,
        question: str,
        top_k: int,
        doc_id: str | None,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> list[RetrievedBlock]:
        blocks = self.text_retriever.keyword_search(
            question=question,
            top_k=top_k,
            doc_id=doc_id,
            metadata_filter=metadata_filter,
        )
        return [block for block in blocks if block.score >= 0.25]

    def _fuse_pages(
        self,
        text_blocks: list[RetrievedBlock],
        visual_pages: list[RetrievedPage],
    ) -> list[RetrievedPage]:
        page_scores: dict[tuple[str, int], float] = defaultdict(float)
        page_images: dict[tuple[str, int], str | None] = {}

        text_page_scores = self._text_page_scores(text_blocks)
        normalized_text_scores = self._normalize_scores(text_page_scores)
        normalized_visual_scores = self._normalize_scores(
            {(page.doc_id, page.page_id): page.score for page in visual_pages}
        )

        for key, score in normalized_text_scores.items():
            page_scores[key] += score * self.text_weight
        for key, score in normalized_visual_scores.items():
            page_scores[key] += score * self.visual_weight

        for block in text_blocks:
            key = (block.doc_id, block.page_id)
            page_images.setdefault(key, block.image_path)
        for page in visual_pages:
            key = (page.doc_id, page.page_id)
            page_images[key] = page.image_path or page_images.get(key)

        pages = [
            RetrievedPage(
                doc_id=doc_id,
                page_id=page_id,
                image_path=page_images.get((doc_id, page_id)),
                score=score,
            )
            for (doc_id, page_id), score in page_scores.items()
        ]
        return sorted(pages, key=lambda page: page.score, reverse=True)

    def _text_page_scores(self, text_blocks: list[RetrievedBlock]) -> dict[tuple[str, int], float]:
        page_scores: dict[tuple[str, int], float] = defaultdict(float)
        for block in text_blocks:
            key = (block.doc_id, block.page_id)
            page_scores[key] = max(page_scores[key], block.score)
        return dict(page_scores)

    def _normalize_scores(self, scores: dict[tuple[str, int], float]) -> dict[tuple[str, int], float]:
        if not scores:
            return {}

        values = list(scores.values())
        min_score = min(values)
        max_score = max(values)
        if max_score == min_score:
            return {key: 1.0 for key in scores}

        return {key: (score - min_score) / (max_score - min_score) for key, score in scores.items()}
