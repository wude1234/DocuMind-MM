from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from urllib import error, request


def main() -> None:
    args = parse_args()
    check_health(args.byaldi_url, "Byaldi sidecar")
    check_health(args.api_url, "DocuMind API")
    upload_result = upload_pdf(args.api_url, args.pdf, args.doc_id)
    query_result = query(args.api_url, args.doc_id, args.question, args.top_k, args.mode)
    assert_result(upload_result, query_result, require_visual=args.require_visual)
    print(json.dumps({"upload": upload_result, "query_debug": query_result["retrieval_debug"]}, ensure_ascii=False, indent=2))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="End-to-end DocuMind-MM health/upload/query check.")
    parser.add_argument("--api-url", default="http://127.0.0.1:8001")
    parser.add_argument("--byaldi-url", default="http://127.0.0.1:8011")
    parser.add_argument("--pdf", required=True)
    parser.add_argument("--doc-id", required=True)
    parser.add_argument("--question", default="这份文档讲了什么？")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--mode", default="hybrid", choices=["text-rag", "hybrid"])
    parser.add_argument("--require-visual", action="store_true")
    return parser.parse_args()


def check_health(base_url: str, name: str) -> None:
    data = get_json(f"{base_url.rstrip('/')}/health", timeout=10)
    if data.get("status") != "ok":
        raise SystemExit(f"{name} unhealthy: {data}")


def upload_pdf(base_url: str, pdf_path: str, doc_id: str) -> dict:
    import requests

    with Path(pdf_path).open("rb") as handle:
        response = requests.post(
            f"{base_url.rstrip('/')}/upload",
            files={"file": (Path(pdf_path).name, handle, "application/pdf")},
            data={"doc_id": doc_id, "parser_backend": "mineru"},
            timeout=900,
        )
    response.raise_for_status()
    return response.json()


def query(base_url: str, doc_id: str, question: str, top_k: int, mode: str) -> dict:
    payload = json.dumps(
        {"doc_id": doc_id, "question": question, "top_k": top_k, "mode": mode},
        ensure_ascii=False,
    ).encode("utf-8")
    req = request.Request(
        f"{base_url.rstrip('/')}/query",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=180) as response:
        return json.loads(response.read().decode("utf-8"))


def assert_result(upload_result: dict, query_result: dict, require_visual: bool) -> None:
    if upload_result.get("block_count", 0) <= 0:
        raise SystemExit(f"upload produced no blocks: {upload_result}")
    if require_visual and upload_result.get("visual_index_count", 0) <= 0:
        raise SystemExit(f"visual index failed: {upload_result}")
    if not query_result.get("retrieved_blocks"):
        raise SystemExit(f"query retrieved no blocks: {query_result}")
    hybrid = query_result.get("retrieval_debug", {}).get("hybrid", {})
    if require_visual and hybrid.get("visual_topk", 0) <= 0:
        raise SystemExit(f"visual search failed: {query_result.get('retrieval_debug')}")


def get_json(url: str, timeout: int) -> dict:
    try:
        with request.urlopen(url, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.URLError as exc:
        raise SystemExit(f"request failed: {url}: {exc}") from exc


if __name__ == "__main__":
    started_at = time.time()
    main()
    print(f"e2e_check_done latency_sec={time.time() - started_at:.3f}")
