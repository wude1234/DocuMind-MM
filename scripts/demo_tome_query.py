from __future__ import annotations

import json
from urllib import request


QUESTIONS = [
    "这篇论文的标题是什么？",
    "表 1 中 TokeBi 相比 SDXL 在 GenEval 上提升了多少？",
    "Figure 7 说明 TokeBi 对 token geometry 有什么影响？",
    "论文提到 TokeBi 的局限是什么？",
]


def main() -> None:
    for index, question in enumerate(QUESTIONS, start=1):
        data = query(question)
        debug = data["retrieval_debug"]
        hybrid = debug.get("hybrid", {})
        print(f"\n### Q{index}: {question}")
        print("ANSWER:", data["answer"].replace("\n", " "))
        print("EVIDENCE_PAGES:", [item["page_id"] for item in data["evidence"]])
        print("RETRIEVED_PAGES:", [item["page_id"] for item in data.get("retrieved_pages", [])])
        print(
            "DEBUG:",
            {
                "retrieved_count": debug.get("retrieved_count"),
                "visual_topk": hybrid.get("visual_topk"),
                "visual_page_blocks": hybrid.get("visual_page_blocks"),
                "latency_sec": debug.get("latency_sec"),
                "reason": debug.get("backend_reason", {}).get("reason"),
            },
        )
        print("HIGHLIGHT:", data.get("highlighted_image_path"))


def query(question: str) -> dict:
    payload = json.dumps(
        {
            "doc_id": "tome_binding_paper",
            "question": question,
            "top_k": 5,
            "mode": "hybrid",
        },
        ensure_ascii=False,
    ).encode("utf-8")
    req = request.Request(
        "http://127.0.0.1:8001/query",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=180) as response:
        return json.loads(response.read().decode("utf-8"))


if __name__ == "__main__":
    main()
