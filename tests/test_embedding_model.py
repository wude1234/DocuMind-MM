from __future__ import annotations

import types

import pytest

from src.index.embedding_model import BGEEmbeddingModel, HuggingFaceBGEClient, MockEmbeddingModel


def test_mock_embedding_model_encode_many_is_stable() -> None:
    model = MockEmbeddingModel(dim=8)
    embeddings = model.encode_many(["alpha", "beta"])

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 8
    assert embeddings[0] == model.encode("alpha")
    assert embeddings[0] != embeddings[1]


def test_bge_embedding_model_uses_batch_encode(monkeypatch) -> None:
    recorded = {}

    class FakeClient:
        def encode(self, texts, batch_size):
            recorded["texts"] = texts
            recorded["batch_size"] = batch_size
            return [[0.1, 0.2], [0.3, 0.4]]

    model = BGEEmbeddingModel(batch_size=7)
    monkeypatch.setattr(model, "_load_client", lambda: FakeClient())

    embeddings = model.encode_many(["first", "second"])

    assert embeddings[0] == pytest.approx([0.4472135955, 0.894427191])
    assert embeddings[1] == pytest.approx([0.6, 0.8])
    assert recorded == {"texts": ["first", "second"], "batch_size": 7}


def test_bge_embedding_model_uses_query_encoder_when_available(monkeypatch) -> None:
    recorded = {}

    class FakeClient:
        def encode(self, texts, batch_size):
            recorded["query_texts"] = texts
            return [[1.0, 0.0]]

        def encode_documents(self, texts, batch_size):
            recorded["doc_texts"] = texts
            return [[0.0, 1.0]]

    model = BGEEmbeddingModel(batch_size=7, normalize_embeddings=False)
    monkeypatch.setattr(model, "_load_client", lambda: FakeClient())

    assert model.encode_many(["document text"]) == [[0.0, 1.0]]
    assert model.encode_query("query text") == [1.0, 0.0]
    assert recorded == {"doc_texts": ["document text"], "query_texts": ["query text"]}


def test_bge_embedding_model_raises_helpful_error_when_flagembedding_missing(monkeypatch) -> None:
    model = BGEEmbeddingModel(provider="flagembedding")

    def fake_import_module(name: str):
        raise ModuleNotFoundError(name)

    monkeypatch.setattr("src.index.embedding_model.importlib.import_module", fake_import_module)
    monkeypatch.setattr(model, "_maybe_add_local_repo", lambda: None)

    with pytest.raises(RuntimeError, match="FlagEmbedding is not installed or importable"):
        model.encode("hello")


def test_bge_embedding_model_builds_flag_model(monkeypatch) -> None:
    captured = {}

    class FakeAutoModel:
        @staticmethod
        def from_finetuned(model_name, **kwargs):
            captured["model_name"] = model_name
            captured["kwargs"] = kwargs
            return types.SimpleNamespace(encode=lambda texts, batch_size: [[1.0] for _ in texts])

    fake_module = types.SimpleNamespace(FlagAutoModel=FakeAutoModel)
    monkeypatch.setattr(
        "src.index.embedding_model.importlib.import_module",
        lambda name: fake_module,
    )

    model = BGEEmbeddingModel(
        model_name="BAAI/bge-m3",
        batch_size=3,
        use_fp16=True,
        query_instruction="Represent this sentence for retrieval:",
        devices="cuda:0,cuda:1",
        normalize_embeddings=False,
        provider="flagembedding",
    )
    monkeypatch.setattr(model, "_maybe_add_local_repo", lambda: None)

    embedding = model.encode("query")

    assert embedding == [1.0]
    assert captured["model_name"] == "BAAI/bge-m3"
    assert captured["kwargs"] == {
        "query_instruction_for_retrieval": "Represent this sentence for retrieval:",
        "use_fp16": True,
        "devices": ["cuda:0", "cuda:1"],
    }


def test_bge_embedding_model_can_skip_normalization(monkeypatch) -> None:
    class FakeClient:
        def encode(self, texts, batch_size):
            return [[3.0, 4.0]]

    model = BGEEmbeddingModel(normalize_embeddings=False)
    monkeypatch.setattr(model, "_load_client", lambda: FakeClient())

    assert model.encode("hello") == [3.0, 4.0]


def test_huggingface_bge_client_prepares_instruction() -> None:
    client = HuggingFaceBGEClient(
        model_name="BAAI/bge-small-zh-v1.5",
        query_instruction="为这个句子生成表示以用于检索：",
    )

    assert client._prepare_texts(["问题"]) == ["为这个句子生成表示以用于检索：问题"]


def test_huggingface_bge_client_supports_document_instruction() -> None:
    client = HuggingFaceBGEClient(
        model_name="Qwen/Qwen3-Embedding-0.6B",
        query_instruction="Instruct: query\nQuery: ",
        document_instruction="Instruct: document\nDocument: ",
    )

    assert client._prepare_texts(["问题"], instruction=client.query_instruction) == [
        "Instruct: query\nQuery: 问题"
    ]
    assert client._prepare_texts(["段落"], instruction=client.document_instruction) == [
        "Instruct: document\nDocument: 段落"
    ]
