from __future__ import annotations

from src.schema import RetrievedBlock
from src.vlm.ollama_client import OllamaClient


class UnusedClient:
    pass


def test_ollama_prompt_numbers_and_combines_evidence() -> None:
    client = OllamaClient(host="http://127.0.0.1:11434", model_name="qwen2.5:7b", client=UnusedClient())
    prompt = client._build_prompt(
        "这份文档讲了什么？",
        [
            RetrievedBlock(
                doc_id="demo",
                page_id=1,
                block_id="b1",
                text="This document explains the upload and query flow.",
                score=0.9,
            ),
            RetrievedBlock(
                doc_id="demo",
                page_id=1,
                block_id="b2",
                text="DocuMind-MM sample PDF",
                score=0.8,
            ),
        ],
    )

    assert "[E1][page=1][block=b1]" in prompt
    assert "[E2][page=1][block=b2]" in prompt
    assert "必须综合所有相关证据" in prompt
    assert "原样包含这些短语" in prompt
    assert "DocuMind-MM sample PDF" in prompt
