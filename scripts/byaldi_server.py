from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
from typing import Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field


class IndexRequest(BaseModel):
    doc_id: str
    page_images: dict[str, str]


class IndexResponse(BaseModel):
    doc_id: str
    indexed_count: int
    index_name: str


class SearchRequest(BaseModel):
    doc_id: str
    query: str
    top_k: int = Field(default=3, ge=1, le=20)


class RetrievedPageResponse(BaseModel):
    doc_id: str
    page_id: int
    image_path: Optional[str] = None
    score: float = 0.0


class SearchResponse(BaseModel):
    doc_id: str
    pages: list[RetrievedPageResponse]


class ByaldiService:
    def __init__(self) -> None:
        self.model_name = os.getenv("VISUAL_INDEX_MODEL_NAME", "vidore/colqwen2-v1.0")
        self.index_root = Path(os.getenv("VISUAL_INDEX_ROOT", "indexes/byaldi_remote"))
        self.index_root.mkdir(parents=True, exist_ok=True)
        self._base_model = None
        self._models_by_doc: dict[str, object] = {}
        self._page_maps: dict[str, dict[int, str]] = {}

    def health(self) -> dict:
        return {
            "status": "ok",
            "model_name": self.model_name,
            "index_root": str(self.index_root),
            "model_loaded": self._base_model is not None,
            "loaded_docs": sorted(self._models_by_doc),
            "ignore_mismatched_sizes": os.getenv("BYALDI_IGNORE_MISMATCHED_SIZES", "0") == "1",
        }

    def index(self, doc_id: str, page_images: dict[str, str]) -> IndexResponse:
        model = self._new_model()
        prepared_dir, page_map = self._prepare_doc_pages(doc_id, page_images)
        if not page_map:
            raise HTTPException(status_code=400, detail="No existing page images were provided.")

        index_name = self._index_name(doc_id)
        model.index(
            input_path=str(prepared_dir),
            index_name=index_name,
            store_collection_with_index=True,
            overwrite=True,
        )
        model.index_name = index_name
        self._page_maps[doc_id] = page_map
        self._models_by_doc[doc_id] = model
        self._write_page_map(doc_id, page_map)
        return IndexResponse(doc_id=doc_id, indexed_count=len(page_map), index_name=index_name)

    def search(self, doc_id: str, query: str, top_k: int) -> SearchResponse:
        self._page_maps.setdefault(doc_id, self._read_page_map(doc_id))
        if not self._page_maps.get(doc_id):
            raise HTTPException(status_code=404, detail=f"Document is not indexed: {doc_id}")

        model = self._models_by_doc.get(doc_id)
        if model is None:
            model = self._load_index(doc_id)
            self._models_by_doc[doc_id] = model
        results = model.search(query, k=top_k)
        pages = [self._to_page(doc_id, item) for item in results[:top_k]]
        return SearchResponse(doc_id=doc_id, pages=pages)

    def _new_model(self):
        model = self._load_pretrained_model()
        self._base_model = model
        return model

    def _load_pretrained_model(self):
        if os.getenv("BYALDI_IGNORE_MISMATCHED_SIZES", "0") == "1":
            self._patch_colqwen_ignore_mismatched_sizes()

        from byaldi import RAGMultiModalModel

        return RAGMultiModalModel.from_pretrained(
            self.model_name,
            index_root=str(self.index_root),
            device=os.getenv("BYALDI_DEVICE", "cuda"),
            verbose=int(os.getenv("BYALDI_VERBOSE", "1")),
        )

    def _patch_colqwen_ignore_mismatched_sizes(self) -> None:
        from colpali_engine.models import ColQwen2

        if getattr(ColQwen2.from_pretrained, "_documind_patched", False):
            return

        original_from_pretrained = ColQwen2.from_pretrained

        def from_pretrained_with_mismatch(*args, **kwargs):
            kwargs.setdefault("ignore_mismatched_sizes", True)
            return original_from_pretrained(*args, **kwargs)

        from_pretrained_with_mismatch._documind_patched = True
        ColQwen2.from_pretrained = from_pretrained_with_mismatch

    def _load_index(self, doc_id: str):
        from byaldi import RAGMultiModalModel

        return RAGMultiModalModel.from_index(
            self._index_name(doc_id),
            index_root=str(self.index_root),
            verbose=0,
        )

    def _prepare_doc_pages(
        self,
        doc_id: str,
        page_images: dict[str, str],
    ) -> tuple[Path, dict[int, str]]:
        doc_dir = self.index_root / "pages" / self._index_name(doc_id)
        if doc_dir.exists():
            shutil.rmtree(doc_dir)
        doc_dir.mkdir(parents=True, exist_ok=True)

        page_map: dict[int, str] = {}
        for page_id_text, image_path in sorted(page_images.items(), key=lambda item: int(item[0])):
            page_id = int(page_id_text)
            source = Path(image_path)
            if not source.exists():
                continue
            target = doc_dir / f"page_{page_id:04d}{source.suffix or '.png'}"
            shutil.copy2(source, target)
            page_map[page_id] = str(source)
        return doc_dir, page_map

    def _to_page(self, doc_id: str, item) -> RetrievedPageResponse:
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
        return RetrievedPageResponse(
            doc_id=doc_id,
            page_id=page_id,
            image_path=image_path or page_map.get(page_id),
            score=score,
        )

    def _page_id_from_rank(self, doc_id: str, raw_page_id: int) -> int:
        page_ids = sorted(self._page_maps.get(doc_id, {}))
        if 1 <= raw_page_id <= len(page_ids):
            return page_ids[raw_page_id - 1]
        return raw_page_id

    def _index_name(self, doc_id: str) -> str:
        safe_doc_id = "".join(char if char.isalnum() or char in {"_", "-"} else "_" for char in doc_id)
        return f"documind_{safe_doc_id}"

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


service = ByaldiService()
app = FastAPI(title="DocuMind-MM Byaldi Visual Index")


@app.get("/health")
def health() -> dict:
    return service.health()


@app.post("/index", response_model=IndexResponse)
def index(request: IndexRequest) -> IndexResponse:
    try:
        return service.index(doc_id=request.doc_id, page_images=request.page_images)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/search", response_model=SearchResponse)
def search(request: SearchRequest) -> SearchResponse:
    try:
        return service.search(doc_id=request.doc_id, query=request.query, top_k=request.top_k)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
