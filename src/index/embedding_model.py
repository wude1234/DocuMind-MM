from __future__ import annotations

import hashlib
import importlib
import os
import sys
import threading
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Iterable, List, Sequence


_DEFAULT_INSTRUCTION = object()


class BaseEmbeddingModel(ABC):
    @abstractmethod
    def encode(self, text: str) -> List[float]:
        raise NotImplementedError

    def encode_many(self, texts: Sequence[str]) -> List[List[float]]:
        return [self.encode(text) for text in texts]


class MockEmbeddingModel(BaseEmbeddingModel):
    def __init__(self, dim: int = 64) -> None:
        self.dim = dim

    def encode(self, text: str) -> List[float]:
        digest = hashlib.sha256(text.encode("utf-8")).digest()
        values: List[float] = []

        for i in range(self.dim):
            byte = digest[i % len(digest)]
            values.append((byte / 255.0) * 2.0 - 1.0)

        return values


class BGEEmbeddingModel(BaseEmbeddingModel):
    def __init__(
        self,
        model_name: str = "BAAI/bge-small-zh-v1.5",
        batch_size: int = 16,
        use_fp16: bool = False,
        query_instruction: str | None = None,
        document_instruction: str | None = None,
        devices: str | None = None,
        normalize_embeddings: bool = True,
        pooling: str = "cls",
        max_length: int = 512,
        provider: str = "hf",
        local_flagembedding_path: str | None = None,
    ) -> None:
        self.model_name = model_name
        self.batch_size = batch_size
        self.use_fp16 = use_fp16
        self.query_instruction = query_instruction
        self.document_instruction = document_instruction
        self.devices = devices
        self.normalize_embeddings = normalize_embeddings
        self.pooling = pooling
        self.max_length = max_length
        self.provider = provider
        self.local_flagembedding_path = local_flagembedding_path
        self._client = None
        self._client_lock = threading.Lock()

    def encode_many(self, texts: Sequence[str], *, is_query: bool = False) -> List[List[float]]:
        if not texts:
            return []

        client = self._get_client()
        if hasattr(client, "encode_documents") and not is_query:
            embeddings = client.encode_documents(
                list(texts),
                batch_size=self.batch_size,
            )
            return self._coerce_embeddings(embeddings)

        embeddings = client.encode(
            list(texts),
            batch_size=self.batch_size,
        )
        return self._coerce_embeddings(embeddings)

    def encode(self, text: str) -> List[float]:
        return self.encode_many([text])[0]

    def encode_query(self, text: str) -> List[float]:
        return self.encode_many([text], is_query=True)[0]

    def _get_client(self):
        if self._client is None:
            with self._client_lock:
                if self._client is None:
                    self._client = self._load_client()
        return self._client

    def _load_client(self):
        if self.provider == "hf":
            return HuggingFaceBGEClient(
                model_name=self.model_name,
                devices=self._parse_devices(),
                use_fp16=self.use_fp16,
                query_instruction=self.query_instruction,
                document_instruction=self.document_instruction,
                pooling=self.pooling,
                max_length=self.max_length,
            )

        if self.provider != "flagembedding":
            raise RuntimeError(f"Unsupported embedding provider: {self.provider}")

        self._maybe_add_local_repo()

        try:
            flag_module = importlib.import_module("FlagEmbedding")
        except Exception as exc:
            raise RuntimeError(
                "FlagEmbedding is not installed or importable. "
                "Install it, fix its torch/torchvision dependencies, or use EMBEDDING_PROVIDER=hf."
            ) from exc

        auto_model = getattr(flag_module, "FlagAutoModel", None)
        if auto_model is None:
            raise RuntimeError("FlagEmbedding import succeeded, but FlagAutoModel was not found.")

        load_kwargs = {
            "query_instruction_for_retrieval": self.query_instruction,
            "use_fp16": self.use_fp16,
            "devices": self._parse_devices(),
        }
        load_kwargs = {key: value for key, value in load_kwargs.items() if value is not None}
        return auto_model.from_finetuned(self.model_name, **load_kwargs)

    def _parse_devices(self):
        if not self.devices:
            return None
        devices = [device.strip() for device in self.devices.split(",") if device.strip()]
        return devices or None

    def _maybe_add_local_repo(self) -> None:
        candidate_paths: Iterable[str] = [
            self.local_flagembedding_path or "",
            str(Path(__file__).resolve().parents[3] / "FlagEmbedding"),
        ]

        for candidate in candidate_paths:
            if not candidate:
                continue
            resolved = Path(candidate).expanduser().resolve()
            if resolved.exists() and str(resolved) not in sys.path:
                sys.path.insert(0, str(resolved))
                return

    def _coerce_embeddings(self, embeddings) -> List[List[float]]:
        if hasattr(embeddings, "tolist"):
            embeddings = embeddings.tolist()

        normalized: List[List[float]] = []
        for item in embeddings:
            if hasattr(item, "tolist"):
                item = item.tolist()
            vector = [float(value) for value in item]
            normalized.append(self._normalize(vector) if self.normalize_embeddings else vector)
        return normalized

    def _normalize(self, vector: List[float]) -> List[float]:
        norm = sum(value * value for value in vector) ** 0.5
        if norm == 0:
            return vector
        return [value / norm for value in vector]


class HuggingFaceBGEClient:
    def __init__(
        self,
        model_name: str,
        devices: list[str] | None = None,
        use_fp16: bool = False,
        query_instruction: str | None = None,
        document_instruction: str | None = None,
        pooling: str = "cls",
        max_length: int = 512,
    ) -> None:
        self.model_name = model_name
        self.devices = devices or []
        self.use_fp16 = use_fp16
        self.query_instruction = query_instruction
        self.document_instruction = document_instruction
        self.pooling = pooling
        self.max_length = max_length
        self._tokenizer = None
        self._model = None
        self._device = None
        self._load_lock = threading.Lock()

    def encode(self, texts: Sequence[str], batch_size: int) -> List[List[float]]:
        return self._encode(texts=texts, batch_size=batch_size, instruction=self.query_instruction)

    def encode_documents(self, texts: Sequence[str], batch_size: int) -> List[List[float]]:
        return self._encode(texts=texts, batch_size=batch_size, instruction=self.document_instruction)

    def _encode(
        self,
        texts: Sequence[str],
        batch_size: int,
        instruction: str | None,
    ) -> List[List[float]]:
        self._load()

        import torch
        import torch.nn.functional as F

        vectors: List[List[float]] = []
        prepared_texts = self._prepare_texts(texts, instruction=instruction)
        with torch.no_grad():
            for start in range(0, len(prepared_texts), batch_size):
                batch = prepared_texts[start : start + batch_size]
                inputs = self._tokenizer(
                    batch,
                    padding=True,
                    truncation=True,
                    max_length=self.max_length,
                    return_tensors="pt",
                ).to(self._device)
                outputs = self._model(**inputs)
                embeddings = self._pool_embeddings(outputs.last_hidden_state, inputs["attention_mask"])
                embeddings = F.normalize(embeddings, p=2, dim=1)
                vectors.extend(embeddings.detach().cpu().tolist())
        return vectors

    def _load(self) -> None:
        if self._model is not None:
            return

        with self._load_lock:
            if self._model is not None:
                return

            self._disable_broken_torchvision()

            import torch
            from transformers import AutoModel, AutoTokenizer

            self._device = self._select_device(torch)
            self._tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self._model = AutoModel.from_pretrained(self.model_name)
            self._model.to(self._device)
            if self.use_fp16 and self._device.type == "cuda":
                self._model.half()
            self._model.eval()

    def _select_device(self, torch):
        if self.devices:
            return torch.device(self.devices[0])
        if torch.cuda.is_available():
            return torch.device("cuda:0")
        return torch.device("cpu")

    def _prepare_texts(
        self,
        texts: Sequence[str],
        instruction: str | None | object = _DEFAULT_INSTRUCTION,
    ) -> list[str]:
        if instruction is _DEFAULT_INSTRUCTION:
            instruction = self.query_instruction
        if not instruction:
            return list(texts)
        return [f"{instruction}{text}" for text in texts]

    def _pool_embeddings(self, hidden_state, attention_mask):
        pooling = self.pooling.lower()
        if pooling in {"last", "last_token"}:
            import torch

            sequence_lengths = attention_mask.sum(dim=1) - 1
            batch_indexes = torch.arange(hidden_state.shape[0], device=hidden_state.device)
            return hidden_state[batch_indexes, sequence_lengths]
        if pooling == "mean":
            expanded_mask = attention_mask.unsqueeze(-1).expand(hidden_state.size()).float()
            masked = hidden_state * expanded_mask
            return masked.sum(dim=1) / expanded_mask.sum(dim=1).clamp(min=1e-9)
        return hidden_state[:, 0]

    def _disable_broken_torchvision(self) -> None:
        os.environ.setdefault("TRANSFORMERS_NO_TORCHVISION", "1")
        try:
            import transformers.utils.import_utils as import_utils
            import transformers.utils as transformers_utils
        except Exception:
            return

        original_is_package_available = import_utils._is_package_available

        def patched_is_package_available(pkg_name: str, return_version: bool = False):
            if pkg_name == "torchvision":
                return (False, "N/A") if return_version else (False, None)
            return original_is_package_available(pkg_name, return_version)

        import_utils._is_package_available = patched_is_package_available
        if hasattr(import_utils.is_torchvision_available, "cache_clear"):
            import_utils.is_torchvision_available.cache_clear()
        import_utils.is_torchvision_available = lambda: False
        if hasattr(transformers_utils, "is_torchvision_available"):
            transformers_utils.is_torchvision_available = lambda: False
