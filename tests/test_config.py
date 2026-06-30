from __future__ import annotations

from src.config import Settings


def test_bge_backend_uses_separate_default_collection(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("PAGE_IMAGES_DIR", str(tmp_path / "page_images"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("EMBEDDING_BACKEND", "bge")
    monkeypatch.delenv("COLLECTION_NAME", raising=False)

    settings = Settings()

    assert settings.collection_name == "documind_text_bge"
    assert settings.embedding_backend == "bge"


def test_collection_name_env_overrides_backend_default(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("PAGE_IMAGES_DIR", str(tmp_path / "page_images"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("EMBEDDING_BACKEND", "bge")
    monkeypatch.setenv("COLLECTION_NAME", "custom_collection")

    settings = Settings()

    assert settings.collection_name == "custom_collection"


def test_qwen3_embedding_uses_separate_default_collection(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("PAGE_IMAGES_DIR", str(tmp_path / "page_images"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.setenv("EMBEDDING_BACKEND", "bge")
    monkeypatch.setenv("EMBEDDING_MODEL_NAME", "/home/zrr/models/Qwen3-Embedding-0.6B")
    monkeypatch.delenv("COLLECTION_NAME", raising=False)

    settings = Settings()

    assert settings.collection_name == "documind_text_qwen3"
    assert settings.reranker_backend == "none"


def test_query_rewrite_defaults_to_rule(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("PAGE_IMAGES_DIR", str(tmp_path / "page_images"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.delenv("QUERY_REWRITE_BACKEND", raising=False)

    settings = Settings()

    assert settings.query_rewrite_backend == "rule"


def test_llm_summary_defaults_to_disabled(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("UPLOAD_DIR", str(tmp_path / "uploads"))
    monkeypatch.setenv("BLOCKS_DIR", str(tmp_path / "blocks"))
    monkeypatch.setenv("PAGE_IMAGES_DIR", str(tmp_path / "page_images"))
    monkeypatch.setenv("VISUALIZATIONS_DIR", str(tmp_path / "visualizations"))
    monkeypatch.setenv("CHROMA_DIR", str(tmp_path / "chroma"))
    monkeypatch.delenv("ENABLE_LLM_SUMMARY", raising=False)

    settings = Settings()

    assert settings.enable_llm_summary is False
