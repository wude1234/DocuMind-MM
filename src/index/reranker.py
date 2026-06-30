from __future__ import annotations

import math
import re
from abc import ABC, abstractmethod
from typing import Iterable

from src.schema import RetrievedBlock


class BaseReranker(ABC):
    @abstractmethod
    def rerank(
        self,
        question: str,
        blocks: list[RetrievedBlock],
        top_k: int | None = None,
    ) -> list[RetrievedBlock]:
        raise NotImplementedError


class NoopReranker(BaseReranker):
    def rerank(
        self,
        question: str,
        blocks: list[RetrievedBlock],
        top_k: int | None = None,
    ) -> list[RetrievedBlock]:
        return blocks[:top_k] if top_k else list(blocks)


class LexicalReranker(BaseReranker):
    def rerank(
        self,
        question: str,
        blocks: list[RetrievedBlock],
        top_k: int | None = None,
    ) -> list[RetrievedBlock]:
        query_terms = self._terms(question)
        if not query_terms:
            return blocks[:top_k] if top_k else list(blocks)

        scored: list[tuple[float, int, RetrievedBlock]] = []
        for index, block in enumerate(blocks):
            score = block.score + self._lexical_score(block.text, query_terms)
            scored.append((score, -index, block.model_copy(update={"score": score})))
        scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
        kept = [block for _, _, block in scored]
        return kept[:top_k] if top_k else kept

    def _terms(self, text: str) -> set[str]:
        terms = {
            match.group(0).lower()
            for match in re.finditer(r"[a-z0-9][a-z0-9_.+\-×/]*", text.lower())
            if len(match.group(0)) >= 2
        }
        expansion_map = {
            "标题": ["title"],
            "表": ["table"],
            "图": ["figure", "fig."],
            "提升": ["improvement", "improves", "geneval"],
            "局限": ["limitations", "failure"],
            "限制": ["limitations", "failure"],
            "用户研究": ["user study", "participants"],
            "计算成本": ["computation costs", "sampling time", "peak memory"],
            "损失": ["loss", "entropy", "bhattacharyya"],
            "基线": ["baseline", "baselines"],
            "几何": ["geometry", "geometrical", "mse", "angle", "norm"],
            "语义绑定": ["semantic binding"],
        }
        for key, values in expansion_map.items():
            if key in text:
                terms.update(value.lower() for value in values)
        return terms

    def _lexical_score(self, text: str, terms: Iterable[str]) -> float:
        lower = text.lower()
        score = 0.0
        for term in terms:
            if term in lower:
                score += 0.14 if " " in term else 0.08
        stripped = lower.lstrip()
        title_like = (
            len(stripped) <= 140
            and not stripped.endswith((".", "。", "!", "?", "！", "？"))
            and not stripped.startswith(("abstract", "introduction", "this "))
        )
        if "title" in terms and title_like:
            score += 0.35
        if stripped.startswith(("table ", "figure ", "fig. ")):
            score += 0.08
        if stripped.startswith("#"):
            score += 0.04
        return min(score, 0.8)


class Qwen3Reranker(BaseReranker):
    def __init__(
        self,
        model_name: str,
        batch_size: int = 4,
        use_fp16: bool = True,
        devices: str | None = None,
        max_length: int = 8192,
        instruction: str | None = None,
    ) -> None:
        self.model_name = model_name
        self.batch_size = batch_size
        self.use_fp16 = use_fp16
        self.devices = devices
        self.max_length = max_length
        self.instruction = instruction or (
            "Given a document question, retrieve the most relevant passages that answer the question"
        )
        self._tokenizer = None
        self._model = None
        self._device = None
        self._yes_token_id = None
        self._no_token_id = None

    def rerank(
        self,
        question: str,
        blocks: list[RetrievedBlock],
        top_k: int | None = None,
    ) -> list[RetrievedBlock]:
        if not blocks:
            return []
        scores = self._score_pairs(question, [block.text for block in blocks])
        scored = [
            (score, -index, block.model_copy(update={"score": self._merge_score(block.score, score)}))
            for index, (block, score) in enumerate(zip(blocks, scores))
        ]
        scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
        kept = [block for _, _, block in scored]
        return kept[:top_k] if top_k else kept

    def _score_pairs(self, question: str, passages: list[str]) -> list[float]:
        self._load()

        import torch

        scores: list[float] = []
        with torch.no_grad():
            for start in range(0, len(passages), self.batch_size):
                batch_passages = passages[start : start + self.batch_size]
                prompts = [self._format_pair(question, passage) for passage in batch_passages]
                inputs = self._tokenizer(
                    prompts,
                    padding=True,
                    truncation=True,
                    max_length=self.max_length,
                    return_tensors="pt",
                ).to(self._device)
                outputs = self._model(**inputs)
                logits = outputs.logits[:, -1, [self._no_token_id, self._yes_token_id]]
                probabilities = torch.nn.functional.softmax(logits, dim=-1)
                scores.extend(probabilities[:, 1].detach().cpu().tolist())
        return [float(score) for score in scores]

    def _load(self) -> None:
        if self._model is not None:
            return

        self._disable_broken_torchvision()

        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self._device = self._select_device(torch)
        self._tokenizer = AutoTokenizer.from_pretrained(self.model_name, padding_side="left")
        self._model = AutoModelForCausalLM.from_pretrained(self.model_name)
        self._model.to(self._device)
        if self.use_fp16 and self._device.type == "cuda":
            self._model.half()
        self._model.eval()
        self._yes_token_id = self._token_id("yes")
        self._no_token_id = self._token_id("no")

    def _select_device(self, torch):
        if self.devices:
            return torch.device(self.devices.split(",")[0].strip())
        if torch.cuda.is_available():
            return torch.device("cuda:0")
        return torch.device("cpu")

    def _token_id(self, token: str) -> int:
        token_ids = self._tokenizer.encode(token, add_special_tokens=False)
        if not token_ids:
            raise RuntimeError(f"Could not resolve reranker token id for {token!r}")
        return int(token_ids[-1])

    def _format_pair(self, question: str, passage: str) -> str:
        return (
            "<|im_start|>system\n"
            "Judge whether the passage is relevant to the query. Answer only yes or no."
            "<|im_end|>\n"
            "<|im_start|>user\n"
            f"Instruction: {self.instruction}\n"
            f"Query: {question}\n"
            f"Passage: {passage}\n"
            "<|im_end|>\n"
            "<|im_start|>assistant\n"
            "Answer:"
        )

    def _merge_score(self, base_score: float, rerank_score: float) -> float:
        if not math.isfinite(base_score):
            base_score = 0.0
        return max(0.0, min(1.0, base_score * 0.25 + rerank_score * 0.75))

    def _disable_broken_torchvision(self) -> None:
        try:
            from src.index.embedding_model import HuggingFaceBGEClient

            HuggingFaceBGEClient(
                model_name=self.model_name,
            )._disable_broken_torchvision()
        except Exception:
            return
