from __future__ import annotations

from src.service import DocuMindService


class DummyOllamaClient:
    def is_available(self) -> bool:
        return True

    def answer(self, question, retrieved_blocks):
        raise AssertionError("not used")


def test_health_reports_mineru_state(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("COLLECTION_NAME", "test_documind_mm")
    monkeypatch.setenv("EMBEDDING_BACKEND", "mock")
    monkeypatch.setenv("MINERU_EXECUTABLE", "missing-mineru")

    from src.config import settings

    settings.upload_dir = tmp_path / "uploads"
    settings.blocks_dir = tmp_path / "blocks"
    settings.page_images_dir = tmp_path / "page_images"
    settings.visualizations_dir = tmp_path / "visualizations"
    settings.chroma_dir = tmp_path / "chroma"
    settings.collection_name = "test_documind_mm"
    settings.embedding_backend = "mock"
    settings.mineru_executable = "missing-mineru"
    settings.visual_index_backend = "mock"

    settings.upload_dir.mkdir(parents=True, exist_ok=True)
    settings.blocks_dir.mkdir(parents=True, exist_ok=True)
    settings.page_images_dir.mkdir(parents=True, exist_ok=True)
    settings.visualizations_dir.mkdir(parents=True, exist_ok=True)
    settings.chroma_dir.mkdir(parents=True, exist_ok=True)

    service = DocuMindService(ollama_client=DummyOllamaClient(), persistent_index=False)
    health = service.health()

    assert health["mineru_available"] is False
    assert health["mineru_executable"] == "missing-mineru"
    assert health["visual_index_available"] is True
    assert health["last_visual_index_error"] is None
    assert health["hybrid_visual_page_block_limit"] == 6
