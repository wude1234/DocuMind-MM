from __future__ import annotations

import httpx

from src.index.visual_index import RemoteVisualIndex


def test_remote_visual_index_add_and_search(monkeypatch) -> None:
    requests = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(request)
        if request.url.path == "/index":
            return httpx.Response(200, json={"indexed_count": 1})
        if request.url.path == "/search":
            return httpx.Response(
                200,
                json={
                    "pages": [
                        {
                            "doc_id": "demo",
                            "page_id": 2,
                            "image_path": "/tmp/page.png",
                            "score": 0.9,
                        }
                    ]
                },
            )
        return httpx.Response(404)

    OriginalClient = httpx.Client

    class DummyClient:
        def __init__(self, timeout):
            self.client = OriginalClient(transport=httpx.MockTransport(handler), timeout=timeout)

        def __enter__(self):
            return self.client

        def __exit__(self, exc_type, exc, tb):
            self.client.close()

    monkeypatch.setattr(httpx, "Client", DummyClient)

    visual_index = RemoteVisualIndex(base_url="http://visual", timeout_sec=10)

    assert visual_index.add_pages("demo", {2: "/tmp/page.png"}) == 1
    pages = visual_index.search("问题", top_k=1, doc_id="demo")

    assert len(requests) == 2
    assert pages[0].page_id == 2
    assert pages[0].image_path == "/tmp/page.png"
    assert pages[0].score == 0.9
