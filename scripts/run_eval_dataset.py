from __future__ import annotations

import argparse
import json
from pathlib import Path
import time

from src.config import settings
from src.schema import EvalCaseResult, EvalDataset, EvalRunResponse, Evidence, QAResult, RetrievedBlock
from src.service import DocuMindService


def main() -> None:
    args = parse_args()
    dataset = EvalDataset.model_validate_json(Path(args.input).read_text(encoding="utf-8"))
    questions = dataset.questions
    if args.question_ids:
        wanted = set(args.question_ids)
        questions = [question for question in questions if question.question_id in wanted]
    if args.limit:
        questions = questions[: args.limit]

    service = DocuMindService(ollama_client=RetrievalOnlyClient() if args.retrieval_only else None)
    started = time.time()
    cases: list[EvalCaseResult] = []
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    for index, question in enumerate(questions, start=1):
        result = service.run_eval([question])
        cases.extend(result.cases)
        if args.flush_each:
            partial = build_response(cases=cases)
            write_outputs(output=output, response=partial, wall_time_sec=time.time() - started)
        print(f"[{index}/{len(questions)}] {question.question_id}", flush=True)
    result = build_response(cases=cases)
    elapsed = time.time() - started

    write_outputs(output=output, response=result, wall_time_sec=elapsed)
    summary = make_summary(result, output=output, wall_time_sec=elapsed)
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run DocuMind-MM eval dataset and persist metrics.")
    parser.add_argument("--input", default=str(settings.registry_dir / "eval_questions.json"))
    parser.add_argument("--output", default=str(settings.root_dir / "outputs" / "eval" / "latest_eval.json"))
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--question-ids", nargs="*", default=[])
    parser.add_argument("--flush-each", action="store_true")
    parser.add_argument("--retrieval-only", action="store_true")
    return parser.parse_args()


class RetrievalOnlyClient:
    def is_available(self) -> bool:
        return True

    def answer(self, question: str, retrieved_blocks: list[RetrievedBlock]) -> QAResult:
        evidence = [
            Evidence(
                doc_id=block.doc_id,
                page_id=block.page_id,
                evidence_text=block.text,
                block_id=block.block_id,
                bbox=block.bbox,
                image_path=block.image_path,
                score=block.score,
            )
            for block in retrieved_blocks
        ]
        snippets = []
        for index, block in enumerate(retrieved_blocks[:8], start=1):
            snippets.append(
                f"[E{index}][doc={block.doc_id}][page={block.page_id}][block={block.block_id}] {block.text}"
            )
        return QAResult(
            answer="检索证据：\n" + "\n".join(snippets),
            evidence=evidence,
            retrieval_debug={"reason": "retrieval_only"},
            latency={},
        )


def build_response(cases: list[EvalCaseResult]) -> EvalRunResponse:
    total = len(cases)
    return EvalRunResponse(
        total=total,
        doc_recall_rate=rate(cases, "doc_recall_hit"),
        answer_term_rate=rate(cases, "answer_term_hit"),
        citation_hit_rate=rate(cases, "citation_hit"),
        avg_latency_sec=round(sum(item.latency_sec for item in cases) / total, 4) if total else 0.0,
        cases=cases,
    )


def rate(cases: list[EvalCaseResult], field: str) -> float:
    valid_cases = [case for case in cases if not case.error]
    if not valid_cases:
        return 0.0
    return round(sum(1 for item in valid_cases if getattr(item, field)) / len(valid_cases), 4)


def write_outputs(output: Path, response: EvalRunResponse, wall_time_sec: float) -> None:
    payload = response.model_dump()
    payload["wall_time_sec"] = round(wall_time_sec, 4)
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    summary = make_summary(response, output=output, wall_time_sec=wall_time_sec)
    summary_path = output.with_name(f"{output.stem}_summary.json")
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")


def make_summary(response: EvalRunResponse, output: Path, wall_time_sec: float) -> dict:
    errors = sum(1 for item in response.cases if item.error)
    return {
        "total": response.total,
        "errors": errors,
        "doc_recall_rate": response.doc_recall_rate,
        "answer_term_rate": response.answer_term_rate,
        "citation_hit_rate": response.citation_hit_rate,
        "avg_latency_sec": response.avg_latency_sec,
        "wall_time_sec": round(wall_time_sec, 4),
        "output": str(output),
    }


if __name__ == "__main__":
    main()
