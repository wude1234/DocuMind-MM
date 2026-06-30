from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

pytestmark = pytest.mark.slow


class DummyService:
    def __init__(self):
        self.text_index = self

    def health(self):
        return {"status": "ok"}

    def doc_ids(self):
        return ["doc"]

    def get_summary_card(self, doc_id):
        from src.schema import DocumentSummaryCard

        return DocumentSummaryCard(doc_id=doc_id, title="Demo Title", keywords=["demo"])

    def build_summary_card(self, doc_id, persist=True):
        return self.get_summary_card(doc_id)

    def run_eval(self, questions):
        from src.schema import EvalRunResponse

        return EvalRunResponse(total=len(questions), doc_recall_rate=1.0)


def test_summary_and_eval_endpoints(monkeypatch, tmp_path) -> None:
    from api import create_app
    from src.config import settings

    static_dir = tmp_path / "static"
    static_dir.mkdir()
    (static_dir / "index.html").write_text("<html>DocuMind-MM</html>", encoding="utf-8")
    settings.static_dir = static_dir
    settings.root_dir = tmp_path
    settings.registry_dir = tmp_path / "registry"
    settings.registry_dir.mkdir()

    client = TestClient(create_app(service=DummyService()))

    summary = client.get("/documents/doc/summary")
    assert summary.status_code == 200
    assert summary.json()["title"] == "Demo Title"

    response = client.post(
        "/eval/run",
        json={
            "questions": [
                {
                    "question_id": "q1",
                    "question": "demo?",
                    "expected_doc_ids": ["doc"],
                    "expected_terms": ["demo"],
                }
            ]
        },
    )
    assert response.status_code == 200
    assert response.json()["total"] == 1
