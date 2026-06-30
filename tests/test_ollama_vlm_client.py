from __future__ import annotations

from src.schema import RetrievedBlock, RetrievedPage
from src.vlm.ollama_vlm_client import OllamaVLMClient


class FailingClient:
    def show(self, model):
        raise RuntimeError("missing model")


class WorkingClient:
    def show(self, model):
        return {"model": model}

    def generate(self, model, prompt, images, stream=False):
        return {"response": f"ok {model} images={len(images)} prompt_has_doc={'[doc=' in prompt}"}


def test_ollama_vlm_degrades_without_existing_page_images(tmp_path) -> None:
    client = OllamaVLMClient(
        host="http://127.0.0.1:11434",
        model_name="qwen2.5vl:7b",
        client=FailingClient(),
    )
    result = client.answer(
        question="图里有什么？",
        retrieved_blocks=[
            RetrievedBlock(
                doc_id="demo",
                page_id=1,
                block_id="b1",
                text="文本证据",
                score=0.5,
            )
        ],
        retrieved_pages=[
            RetrievedPage(
                doc_id="demo",
                page_id=1,
                image_path=str(tmp_path / "missing.png"),
                score=1.0,
            )
        ],
    )

    assert result.retrieval_debug["reason"] == "no_page_images"
    assert result.evidence[0].evidence_text == "文本证据"


def test_ollama_vlm_degrades_when_model_unavailable(tmp_path) -> None:
    image_path = tmp_path / "page.png"
    image_path.write_bytes(b"not a real png but path exists")
    client = OllamaVLMClient(
        host="http://127.0.0.1:11434",
        model_name="qwen2.5vl:7b",
        client=FailingClient(),
    )

    result = client.answer(
        question="图里有什么？",
        retrieved_blocks=[],
        retrieved_pages=[
            RetrievedPage(
                doc_id="demo",
                page_id=1,
                image_path=str(image_path),
                score=1.0,
            )
        ],
    )

    assert result.retrieval_debug["reason"] == "ollama_vlm_unavailable"


def test_ollama_vlm_generates_with_doc_page_citation_prompt(tmp_path) -> None:
    image_path = tmp_path / "page.png"
    image_path.write_bytes(b"fake")
    client = OllamaVLMClient(
        host="http://127.0.0.1:11434",
        model_name="qwen2.5vl:7b",
        client=WorkingClient(),
    )

    result = client.answer(
        question="Figure 1 说明了什么？",
        retrieved_blocks=[
            RetrievedBlock(doc_id="demo", page_id=1, block_id="b1", text="Figure 1 caption", score=1.0)
        ],
        retrieved_pages=[
            RetrievedPage(doc_id="demo", page_id=1, image_path=str(image_path), score=1.0)
        ],
    )

    assert result.retrieval_debug["reason"] == "generated_from_page_images"
    assert "prompt_has_doc=True" in result.answer
