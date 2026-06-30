from __future__ import annotations

import json
import re
from typing import List, Optional

import chromadb
from chromadb.config import Settings

from src.schema import DocumentBlock, DocumentMetadata, RetrievedBlock


class ChromaTextIndex:
    def __init__(
        self,
        persist_dir: str | None,
        collection_name: str,
        embedding_model,
        persistent: bool = True,
    ) -> None:
        self.embedding_model = embedding_model
        if persistent:
            self.client = chromadb.PersistentClient(
                path=persist_dir,
                settings=Settings(anonymized_telemetry=False, allow_reset=False),
            )
        else:
            self.client = chromadb.EphemeralClient(
                settings=Settings(anonymized_telemetry=False, allow_reset=True),
            )
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "DocuMind-MM text index"},
        )

    def add_blocks(self, blocks: List[DocumentBlock]) -> int:
        if not blocks:
            return 0

        self.delete_doc(blocks[0].doc_id)

        ids = [self._storage_id(block) for block in blocks]
        documents = [block.text for block in blocks]
        embeddings = self.embedding_model.encode_many(documents)
        metadatas = [
            {
                "doc_id": block.doc_id,
                "page_id": block.page_id,
                "block_id": block.block_id,
                "block_type": block.block_type,
                "image_path": block.image_path or "",
                "bbox_json": "" if block.bbox is None else json.dumps(block.bbox),
                **block.metadata.compact(),
            }
            for block in blocks
        ]

        self.collection.add(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )
        return len(blocks)

    def search(
        self,
        query: str,
        top_k: int,
        doc_id: Optional[str] = None,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> List[RetrievedBlock]:
        if self.collection.count() == 0:
            return []

        query_embedding = (
            self.embedding_model.encode_query(query)
            if hasattr(self.embedding_model, "encode_query")
            else self.embedding_model.encode(query)
        )
        where = self._build_where(doc_id=doc_id, metadata_filter=metadata_filter)

        result = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=where,
            include=["documents", "metadatas", "distances"],
        )

        items: List[RetrievedBlock] = []
        for storage_id, text, metadata, distance in zip(
            result["ids"][0],
            result["documents"][0],
            result["metadatas"][0],
            result["distances"][0],
        ):
            items.append(
                RetrievedBlock(
                    doc_id=metadata["doc_id"],
                    page_id=int(metadata["page_id"]),
                    block_id=metadata.get("block_id") or storage_id,
                    block_type=metadata["block_type"],
                    text=text,
                    bbox=self._load_bbox(metadata.get("bbox_json")),
                    image_path=metadata["image_path"] or None,
                    metadata=self._load_metadata(metadata),
                    score=max(0.0, 1.0 - float(distance)),
                )
            )

        return items

    def keyword_search(
        self,
        query: str,
        top_k: int,
        doc_id: Optional[str] = None,
        page_ids: Optional[list[int]] = None,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> List[RetrievedBlock]:
        if self.collection.count() == 0 or top_k <= 0:
            return []

        where = self._build_where(
            doc_id=doc_id,
            page_ids=page_ids,
            metadata_filter=metadata_filter,
        )
        result = self.collection.get(where=where, include=["documents", "metadatas"])
        terms = self._keyword_terms(query)
        anchors = self._anchor_terms(query)
        scored_items: list[tuple[float, RetrievedBlock]] = []

        for storage_id, text, metadata in zip(
            result["ids"],
            result["documents"],
            result["metadatas"],
        ):
            score = self._keyword_score(text=text, terms=terms, anchors=anchors)
            if score <= 0:
                continue
            scored_items.append(
                (
                    score,
                    RetrievedBlock(
                        doc_id=metadata["doc_id"],
                        page_id=int(metadata["page_id"]),
                        block_id=metadata.get("block_id") or storage_id,
                        block_type=metadata["block_type"],
                        text=text,
                        bbox=self._load_bbox(metadata.get("bbox_json")),
                        image_path=metadata["image_path"] or None,
                        metadata=self._load_metadata(metadata),
                        score=min(1.0, score / 12.0),
                    ),
                )
            )

        scored_items.sort(key=lambda item: (item[0], -item[1].page_id), reverse=True)
        return [block for _, block in scored_items[:top_k]]

    def get_page_blocks(
        self,
        doc_id: str,
        page_id: int,
        limit: int | None = 5,
        metadata_filter: DocumentMetadata | dict | None = None,
    ) -> List[RetrievedBlock]:
        result = self.collection.get(
            where=self._build_where(
                doc_id=doc_id,
                page_ids=[page_id],
                metadata_filter=metadata_filter,
            ),
            include=["documents", "metadatas"],
        )

        items: List[RetrievedBlock] = []
        for storage_id, text, metadata in zip(
            result["ids"],
            result["documents"],
            result["metadatas"],
        ):
            items.append(
                RetrievedBlock(
                    doc_id=metadata["doc_id"],
                    page_id=int(metadata["page_id"]),
                    block_id=metadata.get("block_id") or storage_id,
                    block_type=metadata["block_type"],
                    text=text,
                    bbox=self._load_bbox(metadata.get("bbox_json")),
                    image_path=metadata["image_path"] or None,
                    metadata=self._load_metadata(metadata),
                    score=0.0,
                )
            )

        sorted_items = sorted(items, key=self._block_sort_key)
        if limit is None or limit <= 0:
            return sorted_items
        return sorted_items[:limit]

    def get_doc_blocks(self, doc_id: str, limit: int | None = None) -> List[RetrievedBlock]:
        if self.collection.count() == 0:
            return []

        result = self.collection.get(where={"doc_id": doc_id}, include=["documents", "metadatas"])
        items: List[RetrievedBlock] = []
        for storage_id, text, metadata in zip(
            result["ids"],
            result["documents"],
            result["metadatas"],
        ):
            items.append(
                RetrievedBlock(
                    doc_id=metadata["doc_id"],
                    page_id=int(metadata["page_id"]),
                    block_id=metadata.get("block_id") or storage_id,
                    block_type=metadata["block_type"],
                    text=text,
                    bbox=self._load_bbox(metadata.get("bbox_json")),
                    image_path=metadata["image_path"] or None,
                    metadata=self._load_metadata(metadata),
                    score=0.0,
                )
            )

        sorted_items = sorted(items, key=lambda block: (block.page_id, self._block_sort_key(block)))
        if limit is None or limit <= 0:
            return sorted_items
        return sorted_items[:limit]

    def doc_stats(self, doc_id: str) -> dict:
        if self.collection.count() == 0:
            return {
                "doc_id": doc_id,
                "block_count": 0,
                "indexed_page_count": 0,
                "max_page_id": 0,
                "page_ids": [],
            }

        result = self.collection.get(where={"doc_id": doc_id}, include=["metadatas"])
        page_ids = sorted({
            int(metadata["page_id"])
            for metadata in result.get("metadatas", [])
            if metadata and metadata.get("page_id") is not None
        })
        return {
            "doc_id": doc_id,
            "block_count": len(result.get("ids", [])),
            "indexed_page_count": len(page_ids),
            "max_page_id": max(page_ids, default=0),
            "page_ids": page_ids,
        }

    def delete_doc(self, doc_id: str) -> None:
        try:
            self.collection.delete(where={"doc_id": doc_id})
        except Exception:
            pass

    def count(self) -> int:
        return self.collection.count()

    def doc_ids(self) -> list[str]:
        if self.collection.count() == 0:
            return []
        result = self.collection.get(include=["metadatas"])
        doc_ids = {
            metadata["doc_id"]
            for metadata in result.get("metadatas", [])
            if metadata and metadata.get("doc_id")
        }
        return sorted(doc_ids)

    def _storage_id(self, block: DocumentBlock) -> str:
        if block.block_id.startswith(f"{block.doc_id}_"):
            return block.block_id
        return f"{block.doc_id}_{block.block_id}"

    def _build_where(
        self,
        doc_id: Optional[str] = None,
        page_ids: Optional[list[int]] = None,
        metadata_filter: DocumentMetadata | dict | None = None,
    ):
        filters = []
        if doc_id:
            filters.append({"doc_id": doc_id})
        if page_ids:
            filters.append({"page_id": {"$in": [int(page_id) for page_id in page_ids]}})
        for key, value in self._metadata_filter_items(metadata_filter).items():
            filters.append({key: value})
        if not filters:
            return None
        if len(filters) == 1:
            return filters[0]
        return {"$and": filters}

    def _metadata_filter_items(
        self,
        metadata_filter: DocumentMetadata | dict | None,
    ) -> dict[str, str]:
        if metadata_filter is None:
            return {}
        if isinstance(metadata_filter, DocumentMetadata):
            return metadata_filter.compact()
        return {
            str(key): str(value)
            for key, value in metadata_filter.items()
            if key in DocumentMetadata.model_fields and value is not None and str(value).strip()
        }

    def _load_bbox(self, value: str | None):
        if not value:
            return None
        try:
            bbox = json.loads(value)
        except json.JSONDecodeError:
            return None
        if not isinstance(bbox, list):
            return None
        return [float(item) for item in bbox]

    def _block_sort_key(self, block: RetrievedBlock):
        if block.bbox and len(block.bbox) >= 2:
            return (float(block.bbox[1]), float(block.bbox[0]))
        return (block.block_id,)

    def _load_metadata(self, metadata: dict) -> DocumentMetadata:
        return DocumentMetadata(
            **{
                key: metadata.get(key)
                for key in DocumentMetadata.model_fields
                if metadata.get(key)
            }
        )

    def _keyword_terms(self, query: str) -> set[str]:
        lower = query.lower()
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
            "组件": ["component", "consists", "capo", "atm"],
            "组成": ["component", "consists", "capo", "atm"],
            "几何": ["geometrical", "geometry"],
            "属性": ["properties", "norm", "angle", "angular"],
            "语义绑定": ["semantic binding"],
            "评测": ["evaluation", "metric", "metrics"],
            "指标": ["metric", "metrics", "blip-vqa", "geneval", "cic", "vqascore", "viescore"],
            "提升": ["improvement", "improves", "outperforms"],
            "数据集": ["dataset", "prompts"],
            "构造": ["construct", "constructed", "template"],
            "局限": ["limitation", "limitations", "failure", "multiple attributes", "counting", "spatial"],
            "限制": ["limitation", "limitations", "failure"],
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
            if key in query:
                terms.update(value.lower() for value in values)
        return terms

    def _anchor_terms(self, query: str) -> set[str]:
        lower = query.lower()
        anchors: set[str] = set()
        for match in re.finditer(r"(?:table|表)\s*([0-9]+)", lower):
            anchors.add(f"table {match.group(1)}")
        for match in re.finditer(r"(?:figure|fig\.?|图)\s*([0-9]+)", lower):
            anchors.add(f"figure {match.group(1)}")
            anchors.add(f"fig. {match.group(1)}")
        if "局限" in query or "限制" in query or "limitation" in lower:
            anchors.add("limitations")
        if "ets" in lower:
            anchors.add("end token substitution")
            anchors.add("ets")
        if "end token substitution" in lower:
            anchors.add("end token substitution")
        if "用户研究" in query or "user study" in lower:
            anchors.add("user study")
        if "计算成本" in query or "computation" in lower:
            anchors.add("computation costs")
        return anchors

    def _keyword_score(self, text: str, terms: set[str], anchors: set[str]) -> float:
        lower = text.lower()
        score = 0.0
        for anchor in anchors:
            if anchor in lower:
                score += 8.0
        for term in terms:
            if term in lower:
                score += 2.0 if " " in term else 1.0
        stripped = lower.lstrip()
        if stripped.startswith(("table ", "figure ", "fig. ")):
            score += 1.0
        if stripped.startswith("#"):
            score += 0.5
        return score
