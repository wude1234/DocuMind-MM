from __future__ import annotations

from pathlib import Path
from typing import List

import ollama

from src.schema import Evidence, QAResult, RetrievedBlock, RetrievedPage


class OllamaVLMClient:
    def __init__(self, host: str, model_name: str, client=None, timeout_sec: float = 45) -> None:
        self.host = host
        self.model_name = model_name
        self.client = client or ollama.Client(host=host, timeout=timeout_sec)

    def is_available(self) -> bool:
        try:
            self.client.show(self.model_name)
            return True
        except Exception:
            return False

    def answer(
        self,
        question: str,
        retrieved_blocks: List[RetrievedBlock],
        retrieved_pages: List[RetrievedPage],
    ) -> QAResult:
        image_paths = self._select_existing_images(retrieved_pages)
        if not image_paths:
            return QAResult(
                answer="没有可用页面图像，无法执行视觉问答。",
                evidence=self._build_evidence(retrieved_blocks),
                retrieval_debug={"reason": "no_page_images"},
                latency={},
            )

        if not self.is_available():
            return QAResult(
                answer="Ollama 视觉模型当前不可用，已返回文本检索证据。",
                evidence=self._build_evidence(retrieved_blocks),
                retrieval_debug={"reason": "ollama_vlm_unavailable"},
                latency={},
            )

        prompt = self._build_prompt(question, retrieved_blocks, retrieved_pages)
        try:
            response = self.client.generate(
                model=self.model_name,
                prompt=prompt,
                images=image_paths,
                stream=False,
            )
            return QAResult(
                answer=response["response"].strip(),
                evidence=self._build_evidence(retrieved_blocks),
                retrieval_debug={
                    "reason": "generated_from_page_images",
                    "vlm_model": self.model_name,
                    "image_count": len(image_paths),
                },
                latency={},
            )
        except Exception as exc:
            return QAResult(
                answer=f"视觉答案生成失败，先返回文本检索证据。错误：{exc}",
                evidence=self._build_evidence(retrieved_blocks),
                retrieval_debug={"reason": "vlm_generation_error"},
                latency={},
            )

    def _build_prompt(
        self,
        question: str,
        retrieved_blocks: List[RetrievedBlock],
        retrieved_pages: List[RetrievedPage],
    ) -> str:
        text_context = "\n\n".join(
            f"[E{index}][page={block.page_id}][block={block.block_id}][doc={block.doc_id}][score={block.score:.4f}]\n{block.text}"
            for index, block in enumerate(retrieved_blocks, start=1)
        )
        page_context = "\n".join(
            f"[P{index}][page={page.page_id}][doc={page.doc_id}][score={page.score:.4f}] {page.image_path or ''}"
            for index, page in enumerate(retrieved_pages, start=1)
        )
        return (
            "你是一个多模态文档问答助手。请同时参考页面图像和 OCR/解析文本证据。"
            "如果图像和文本冲突，优先说明无法确认，不要编造。"
            "如果问题涉及 Figure、图、图表、曲线、坐标轴、legend、视觉趋势，必须先描述图像中可见信息，再结合文本证据。"
            "如果页面或文本中出现命令、端口、路径、配置项、Pod/容器名、组件名、状态值和关键英文短语，"
            "必须在中文答案中原样保留，例如 19530、9091、milvus-querynode-1、CrashLoopBackOff、MinIO/S3、object storage、metadata。"
            "回答必须带定位引用，格式为 [doc=...][page=...]，如有文本证据也引用 [E1]。\n\n"
            f"检索页面：\n{page_context}\n\n"
            f"文本证据：\n{text_context}\n\n"
            f"问题：{question}\n\n"
            "输出格式：\n"
            "简洁答案：用 1-3 句话回答。\n"
            "依据：引用 [doc=...][page=...] 和证据编号。"
        )

    def _select_existing_images(self, retrieved_pages: List[RetrievedPage]) -> list[str]:
        paths: list[str] = []
        seen: set[str] = set()
        for page in retrieved_pages:
            if not page.image_path:
                continue
            path = str(Path(page.image_path))
            if path in seen or not Path(path).exists():
                continue
            seen.add(path)
            paths.append(path)
        return paths

    def _build_evidence(self, retrieved_blocks: List[RetrievedBlock]) -> List[Evidence]:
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
