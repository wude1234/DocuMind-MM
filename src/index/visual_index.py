from __future__ import annotations

from abc import ABC, abstractmethod
import json
from pathlib import Path
import shutil
from typing import Any

import httpx
from src.schema import RetrievedPage


class BaseVisualIndex(ABC):
    @abstractmethod
    def add_pages(self, doc_id: str, page_images: dict[int, str]) -> int:
        raise NotImplementedError

    @abstractmethod
    def search(self, query: str, top_k: int, doc_id: str | None = None) -> list[RetrievedPage]:
        raise NotImplementedError


class MockVisualIndex(BaseVisualIndex):
    def __init__(self) -> None:
        self._pages: list[RetrievedPage] = []

    def add_pages(self, doc_id: str, page_images: dict[int, str]) -> int:
        self._pages = [page for page in self._pages if page.doc_id != doc_id]
        for page_id, image_path in sorted(page_images.items()):
            self._pages.append(
                RetrievedPage(
                    doc_id=doc_id,
                    page_id=page_id,
                    image_path=str(image_path),
                    score=1.0 / page_id,
                )
            )
        return len(page_images)

    def search(self, query: str, top_k: int, doc_id: str | None = None) -> list[RetrievedPage]:
        candidates = [page for page in self._pages if doc_id is None or page.doc_id == doc_id]
        candidates = sorted(candidates, key=lambda page: page.score, reverse=True)
        return candidates[:top_k]


class ByaldiVisualIndex(BaseVisualIndex):
    def __init__(self, model_name: str = "vidore/colqwen2-v1.0", index_root: str | Path = "indexes/byaldi") -> None:
        self.model_name = model_name
        self.index_root = Path(index_root)
        self.index_root.mkdir(parents=True, exist_ok=True)
        self._model = None
        self._indexed_docs: set[str] = set()
        self._page_maps: dict[str, dict[int, str]] = {}

    def add_pages(self, doc_id: str, page_images: dict[int, str]) -> int:
        model = self._get_model()
        prepared_dir, page_map = self._prepare_doc_pages(doc_id=doc_id, page_images=page_images)
        if not page_map:
            return 0

        index_name = self._index_name(doc_id)
        model.index(
            input_path=str(prepared_dir),
            index_name=index_name,
            store_collection_with_index=True,
            overwrite=True,
        )
        self._indexed_docs.add(doc_id)
        self._page_maps[doc_id] = page_map
        self._write_page_map(doc_id, page_map)
        return len(page_map)

    def search(self, query: str, top_k: int, doc_id: str | None = None) -> list[RetrievedPage]:
        if doc_id is None:
            return []
        if doc_id not in self._indexed_docs and not self._page_map_path(doc_id).exists():
            return []

        self._page_maps.setdefault(doc_id, self._read_page_map(doc_id))
        model = self._get_model()
        results = model.search(query, k=top_k, index_name=self._index_name(doc_id))
        return [self._to_retrieved_page(doc_id, item) for item in results[:top_k]]

    def _get_model(self):
        if self._model is None:
            try:
                from byaldi import RAGMultiModalModel
            except Exception as exc:
                raise RuntimeError(
                    "Byaldi is not installed or importable. Use VISUAL_INDEX_BACKEND=mock "
                    "or install byaldi/ColPali dependencies."
                ) from exc
            self._model = RAGMultiModalModel.from_pretrained(self.model_name)
        return self._model

    def _index_name(self, doc_id: str) -> str:
        safe_doc_id = "".join(char if char.isalnum() or char in {"_", "-"} else "_" for char in doc_id)
        return f"documind_{safe_doc_id}"

    def _to_retrieved_page(self, doc_id: str, item) -> RetrievedPage:
        if isinstance(item, dict):
            raw_page_id = int(item.get("page_num") or item.get("page_id") or 1)
            score = float(item.get("score") or 0.0)
            image_path = item.get("image_path")
        else:
            raw_page_id = int(getattr(item, "page_num", None) or getattr(item, "page_id", None) or 1)
            score = float(getattr(item, "score", None) or 0.0)
            image_path = getattr(item, "image_path", None)
        page_map = self._page_maps.get(doc_id, {})
        page_id = raw_page_id if raw_page_id in page_map else self._page_id_from_rank(doc_id, raw_page_id)
        image_path = image_path or page_map.get(page_id)
        return RetrievedPage(doc_id=doc_id, page_id=page_id, image_path=image_path, score=score)

    def _prepare_doc_pages(self, doc_id: str, page_images: dict[int, str]) -> tuple[Path, dict[int, str]]:
        doc_dir = self.index_root / "pages" / self._index_name(doc_id)
        if doc_dir.exists():
            shutil.rmtree(doc_dir)
        doc_dir.mkdir(parents=True, exist_ok=True)

        page_map: dict[int, str] = {}
        for page_id, image_path in sorted(page_images.items()):
            source = Path(image_path)
            if not source.exists():
                continue
            target = doc_dir / f"page_{page_id:04d}{source.suffix or '.png'}"
            shutil.copy2(source, target)
            page_map[int(page_id)] = str(source)
        return doc_dir, page_map

    def _page_id_from_rank(self, doc_id: str, raw_page_id: int) -> int:
        page_ids = sorted(self._page_maps.get(doc_id, {}))
        if 1 <= raw_page_id <= len(page_ids):
            return page_ids[raw_page_id - 1]
        return raw_page_id

    def _page_map_path(self, doc_id: str) -> Path:
        return self.index_root / f"{self._index_name(doc_id)}_pages.json"

    def _write_page_map(self, doc_id: str, page_map: dict[int, str]) -> None:
        payload = {str(page_id): image_path for page_id, image_path in page_map.items()}
        self._page_map_path(doc_id).write_text(
            json.dumps(payload, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    def _read_page_map(self, doc_id: str) -> dict[int, str]:
        path = self._page_map_path(doc_id)
        if not path.exists():
            return {}
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
        return {int(page_id): str(image_path) for page_id, image_path in payload.items()}


class RemoteVisualIndex(BaseVisualIndex):
    def __init__(self, base_url: str, timeout_sec: int = 600) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_sec = timeout_sec

    def add_pages(self, doc_id: str, page_images: dict[int, str]) -> int:
        payload = {
            "doc_id": doc_id,
            "page_images": {str(page_id): image_path for page_id, image_path in page_images.items()},
        }
        data = self._post("/index", payload)
        return int(data.get("indexed_count") or 0)

    def search(self, query: str, top_k: int, doc_id: str | None = None) -> list[RetrievedPage]:
        if doc_id is None:
            return []
        data = self._post(
            "/search",
            {
                "doc_id": doc_id,
                "query": query,
                "top_k": top_k,
            },
        )
        return [
            RetrievedPage(
                doc_id=item.get("doc_id") or doc_id,
                page_id=int(item.get("page_id") or 1),
                image_path=item.get("image_path"),
                score=float(item.get("score") or 0.0),
            )
            for item in data.get("pages", [])
        ]

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        try:
            with httpx.Client(timeout=self.timeout_sec) as client:
                response = client.post(f"{self.base_url}{path}", json=payload)
                response.raise_for_status()
                return response.json()
        except Exception as exc:
            raise RuntimeError(f"Remote visual index request failed: {exc}") from exc
