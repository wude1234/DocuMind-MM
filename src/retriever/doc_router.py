from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
import re

from src.index.chroma_text_index import ChromaTextIndex


@dataclass(frozen=True)
class RoutedDocument:
    doc_id: str
    score: float
    dense_hits: int = 0
    keyword_hits: int = 0
    lexical_score: float = 0.0


class DocumentRouter:
    def __init__(
        self,
        text_index: ChromaTextIndex,
        query_rewriter=None,
        top_n: int = 3,
        dense_top_k: int = 24,
        keyword_top_k: int = 32,
        profile_block_limit: int = 40,
        profile_provider=None,
    ) -> None:
        self.text_index = text_index
        self.query_rewriter = query_rewriter
        self.profile_provider = profile_provider
        self.top_n = max(1, top_n)
        self.dense_top_k = max(0, dense_top_k)
        self.keyword_top_k = max(0, keyword_top_k)
        self.profile_block_limit = max(1, profile_block_limit)
        self._doc_ids_cache: list[str] | None = None
        self._profile_cache: dict[str, str] = {}

    def invalidate(self, doc_id: str | None = None) -> None:
        self._doc_ids_cache = None
        if doc_id is None:
            self._profile_cache.clear()
            return
        self._profile_cache.pop(doc_id, None)

    def route(
        self,
        question: str,
        candidate_doc_ids: list[str] | None = None,
        top_n: int | None = None,
    ) -> tuple[list[str], dict]:
        doc_ids = self._candidate_doc_ids(candidate_doc_ids)
        if not doc_ids:
            return [], {
                "reason": "no_indexed_docs",
                "candidate_doc_count": 0,
                "routed_doc_ids": [],
                "candidates": [],
            }

        requested_top_n = max(1, top_n or self.top_n)
        retrieval_question = self._rewrite_question(question)
        allowed = set(doc_ids)
        scores: dict[str, float] = defaultdict(float)
        dense_hits: dict[str, int] = defaultdict(int)
        keyword_hits: dict[str, int] = defaultdict(int)
        lexical_scores: dict[str, float] = defaultdict(float)

        dense_blocks = self._safe_dense_search(retrieval_question)
        for rank, block in enumerate(dense_blocks):
            if block.doc_id not in allowed:
                continue
            dense_hits[block.doc_id] += 1
            scores[block.doc_id] += max(block.score, 0.0) * 0.8 + self._rank_bonus(rank, 0.3)

        keyword_blocks = self._safe_keyword_search(retrieval_question)
        for rank, block in enumerate(keyword_blocks):
            if block.doc_id not in allowed:
                continue
            keyword_hits[block.doc_id] += 1
            scores[block.doc_id] += max(block.score, 0.0) * 1.6 + self._rank_bonus(rank, 0.6)

        query_terms = self._terms(retrieval_question)
        for doc_id in doc_ids:
            profile_text = self._profile_text(doc_id)
            lexical_score = self._lexical_score(profile_text, query_terms)
            lexical_scores[doc_id] = lexical_score
            scores[doc_id] += lexical_score

        ranked = sorted(
            (
                RoutedDocument(
                    doc_id=doc_id,
                    score=round(scores[doc_id], 6),
                    dense_hits=dense_hits[doc_id],
                    keyword_hits=keyword_hits[doc_id],
                    lexical_score=round(lexical_scores[doc_id], 6),
                )
                for doc_id in doc_ids
            ),
            key=lambda item: (item.score, item.keyword_hits, item.dense_hits, item.doc_id),
            reverse=True,
        )
        positive_ranked = [item for item in ranked if item.score > 0]
        selected = positive_ranked[:requested_top_n] or ranked[:requested_top_n]
        routed_doc_ids = [item.doc_id for item in selected]

        return routed_doc_ids, {
            "reason": "routed",
            "top_n": requested_top_n,
            "candidate_doc_count": len(doc_ids),
            "routed_doc_ids": routed_doc_ids,
            "query_rewrite_backend": "rule" if self.query_rewriter is not None else "none",
            "retrieval_question": retrieval_question if retrieval_question != question else None,
            "dense_top_k": self.dense_top_k,
            "keyword_top_k": self.keyword_top_k,
            "profile_block_limit": self.profile_block_limit,
            "candidates": [item.__dict__ for item in ranked[: max(requested_top_n, 8)]],
        }

    def _candidate_doc_ids(self, candidate_doc_ids: list[str] | None) -> list[str]:
        if candidate_doc_ids:
            seen: set[str] = set()
            unique: list[str] = []
            for doc_id in candidate_doc_ids:
                if doc_id in seen:
                    continue
                seen.add(doc_id)
                unique.append(doc_id)
            return unique
        if self._doc_ids_cache is None:
            self._doc_ids_cache = self.text_index.doc_ids()
        return list(self._doc_ids_cache)

    def _rewrite_question(self, question: str) -> str:
        if self.query_rewriter is None:
            return question
        return self.query_rewriter.rewrite(question)

    def _safe_dense_search(self, question: str):
        if self.dense_top_k <= 0:
            return []
        try:
            return self.text_index.search(query=question, top_k=self.dense_top_k)
        except Exception:
            return []

    def _safe_keyword_search(self, question: str):
        if self.keyword_top_k <= 0:
            return []
        try:
            return self.text_index.keyword_search(query=question, top_k=self.keyword_top_k)
        except Exception:
            return []

    def _profile_text(self, doc_id: str) -> str:
        cached = self._profile_cache.get(doc_id)
        if cached is not None:
            return cached

        extra_profile = ""
        if self.profile_provider is not None:
            try:
                extra_profile = self.profile_provider(doc_id) or ""
            except Exception:
                extra_profile = ""
        blocks = self.text_index.get_doc_blocks(doc_id=doc_id, limit=self.profile_block_limit)
        headings = [
            block.text
            for block in blocks
            if self._looks_like_heading_or_caption(block.text)
        ][:12]
        early = [block.text for block in blocks[: min(len(blocks), 16)]]
        profile_text = "\n".join([doc_id.replace("_", " "), extra_profile, *headings, *early])
        self._profile_cache[doc_id] = profile_text
        return profile_text

    def _terms(self, text: str) -> set[str]:
        lower = text.lower()
        terms = {
            match.group(0)
            for match in re.finditer(r"[a-z0-9][a-z0-9_.+\-×/]*", lower)
            if len(match.group(0)) >= 2
        }
        phrase_hints = {
            "提示遗忘": ["prompt forgetting", "prompt reinjection"],
            "重注入": ["reinjection", "prompt reinjection"],
            "跨模态": ["cross-modal", "cross modal", "interaction"],
            "图像编辑": ["image editing", "editing"],
            "注意力": ["attention"],
            "扩散": ["diffusion", "diffusion transformer"],
            "文本条件": ["text-conditioned", "text conditioning"],
            "mmdit": ["mmdit", "multimodal diffusion transformer"],
            "表": ["table"],
            "图": ["figure", "fig."],
        }
        for key, values in phrase_hints.items():
            if key in text:
                terms.update(values)
        return terms

    def _lexical_score(self, profile_text: str, terms: set[str]) -> float:
        if not terms:
            return 0.0
        lower = profile_text.lower()
        score = 0.0
        for term in terms:
            if term in lower:
                score += 0.6 if " " in term else 0.35
        return min(score, 8.0)

    def _looks_like_heading_or_caption(self, text: str) -> bool:
        stripped = text.strip()
        if not stripped:
            return False
        lower = stripped.lower()
        if lower.startswith(("table ", "figure ", "fig. ", "abstract", "introduction", "conclusion")):
            return True
        if stripped.startswith("#"):
            return True
        return len(stripped) <= 160 and not stripped.endswith((".", "。", "!", "?", "！", "？"))

    def _rank_bonus(self, rank: int, weight: float) -> float:
        return weight / float(rank + 1)
