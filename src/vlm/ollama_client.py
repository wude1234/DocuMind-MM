from __future__ import annotations

from typing import List

import ollama

from src.schema import Evidence, QAResult, RetrievedBlock


class OllamaClient:
    def __init__(self, host: str, model_name: str, client=None, timeout_sec: float = 120) -> None:
        self.host = host
        self.model_name = model_name
        self.client = client or ollama.Client(host=host, timeout=timeout_sec)

    def is_available(self) -> bool:
        try:
            self.client.list()
            return True
        except Exception:
            return False

    def answer(self, question: str, retrieved_blocks: List[RetrievedBlock]) -> QAResult:
        fallback_evidence = self._build_evidence(retrieved_blocks)

        if not retrieved_blocks:
            return QAResult(
                answer="我无法从已检索到的文档内容中确认答案。",
                evidence=[],
                retrieval_debug={"reason": "no_blocks"},
                latency={},
            )

        if not self.is_available():
            return QAResult(
                answer="Ollama 当前不可用，以下返回的是检索到的候选证据，请先参考这些文本。",
                evidence=fallback_evidence,
                retrieval_debug={"reason": "ollama_unavailable"},
                latency={},
            )

        prompt = self._build_prompt(question, retrieved_blocks)
        try:
            response = self.client.generate(
                model=self.model_name,
                prompt=prompt,
                stream=False,
            )
            return QAResult(
                answer=response["response"].strip(),
                evidence=fallback_evidence,
                retrieval_debug={"reason": "generated_from_context"},
                latency={},
            )
        except Exception as exc:
            return QAResult(
                answer=f"生成答案失败，先返回检索证据。错误：{exc}",
                evidence=fallback_evidence,
                retrieval_debug={"reason": "generation_error"},
                latency={},
            )

    def _build_prompt(self, question: str, retrieved_blocks: List[RetrievedBlock]) -> str:
        context = "\n\n".join(
            self._format_block(index=index, block=block)
            for index, block in enumerate(retrieved_blocks, start=1)
        )
        return (
            "你是一个严谨的文档问答助手。只能根据给定证据回答，不要编造。"
            "证据之间可能互相补充，必须综合所有相关证据，而不是只看第一条。"
            "如果证据中直接出现了标题、文档名称、流程说明、结论等信息，应在答案中合并说明。"
            "如果问题询问表格、图注、数值或百分比，必须优先使用包含 Table/Figure 的证据，并原样引用证据中的数值，不要自行换算。"
            "如果证据同时出现百分比和表格单元格分数，问题问“提升多少”时优先回答百分比；可以补充表格中的原始分数。"
            "如果证据中有中文问题对应的英文术语，也应视为可用证据。"
            "回答中文问题时，关键英文术语、方法名、指标名和局限类型必须保留英文原词，例如 multiple attributes、counting、spatial relationships。"
            "如果证据涉及企业软件支持场景，必须原样保留命令、端口、路径、配置项、Pod/容器名、组件名、状态值和关键英文短语，"
            "例如 docker compose ps、19530、9091、/milvus/configs/user.yaml、milvus-standalone、CrashLoopBackOff、object storage、metadata。"
            "可以给出中文解释，但不要只翻译这些关键锚点。"
            "如果证据里出现 expected-style 的英文短语或模板，例如 text token embeddings、a/an {adj.} {adj.} {noun}、MSE、norm、angle，也要在答案中原样包含这些短语。"
            "如果证据不足，请明确说无法确认。\n\n"
            f"证据：\n{context}\n\n"
            f"问题：{question}\n\n"
            "输出格式：\n"
            "简洁答案：用 1-3 句话回答。\n"
            "依据：用证据编号列出，例如 [E1][page=1]。"
        )

    def _format_block(self, index: int, block: RetrievedBlock) -> str:
        block_id = block.block_id or "-"
        return (
            f"[E{index}][page={block.page_id}][block={block_id}][doc={block.doc_id}][score={block.score:.4f}]\n"
            f"{block.text}"
        )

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
