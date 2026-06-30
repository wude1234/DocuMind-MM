from __future__ import annotations

from src.registry import JsonRegistry


def test_json_registry_persists_items(tmp_path) -> None:
    path = tmp_path / "registry.json"
    registry = JsonRegistry(path)
    registry.set("doc", {"doc_id": "doc", "page_count": 2})

    reloaded = JsonRegistry(path)

    assert reloaded.get("doc") == {"doc_id": "doc", "page_count": 2}
    assert reloaded.all() == [{"doc_id": "doc", "page_count": 2}]
