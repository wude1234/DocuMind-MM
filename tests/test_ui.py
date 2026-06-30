from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.slow


class DummyService:
    def health(self):
        return {"status": "ok"}


def test_ui_and_static_file(monkeypatch, tmp_path) -> None:
    from api import create_app
    from src.config import settings

    static_dir = tmp_path / "static"
    static_dir.mkdir()
    (static_dir / "index.html").write_text("<html>DocuMind-MM</html>", encoding="utf-8")
    settings.static_dir = static_dir
    settings.root_dir = tmp_path

    allowed = tmp_path / "allowed.txt"
    allowed.write_text("ok", encoding="utf-8")
    outside = tmp_path.parent / "outside.txt"
    outside.write_text("no", encoding="utf-8")

    client = TestClient(create_app(service=DummyService()))

    ui_response = client.get("/ui")
    assert ui_response.status_code == 200
    assert "DocuMind-MM" in ui_response.text

    file_response = client.get("/static-file", params={"path": str(allowed)})
    assert file_response.status_code == 200
    assert file_response.text == "ok"

    denied_response = client.get("/static-file", params={"path": str(outside)})
    assert denied_response.status_code == 403
