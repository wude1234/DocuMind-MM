from __future__ import annotations

from pathlib import Path

from src.index.visual_index import ByaldiVisualIndex


class DummyByaldiModel:
    def __init__(self) -> None:
        self.index_calls = []

    def index(self, **kwargs):
        self.index_calls.append(kwargs)

    def search(self, query, k, index_name):
        return [{"page_num": 1, "score": 0.7}]


def test_byaldi_visual_index_preserves_original_page_image_paths(tmp_path, monkeypatch) -> None:
    image_path = tmp_path / "page.png"
    image_path.write_bytes(b"fake image")
    visual_index = ByaldiVisualIndex(model_name="dummy", index_root=tmp_path / "byaldi")
    model = DummyByaldiModel()
    monkeypatch.setattr(visual_index, "_get_model", lambda: model)

    count = visual_index.add_pages("demo", {3: str(image_path)})
    results = visual_index.search("问题", top_k=1, doc_id="demo")

    assert count == 1
    assert model.index_calls
    assert Path(model.index_calls[0]["input_path"]).exists()
    assert results[0].page_id == 3
    assert results[0].image_path == str(image_path)
    assert results[0].score == 0.7
