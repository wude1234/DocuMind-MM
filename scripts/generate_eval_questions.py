from __future__ import annotations

import argparse
from pathlib import Path

from src.config import settings
from src.registry import JsonRegistry
from src.schema import EvalDataset, EvalQuestion
from src.service import DocuMindService


def main() -> None:
    args = parse_args()
    service = DocuMindService()
    registry = JsonRegistry(settings.registry_dir / "documents.json")
    indexed_doc_ids = service.text_index.doc_ids()
    registry_doc_ids = [
        document["doc_id"]
        for document in registry.all()
        if document.get("doc_id")
    ]
    candidate_doc_ids = registry_doc_ids or indexed_doc_ids
    doc_ids = args.doc_ids or [
        doc_id
        for doc_id in candidate_doc_ids
        if service.text_index.doc_stats(doc_id)["block_count"] >= args.min_blocks
    ]
    if args.limit:
        doc_ids = doc_ids[: args.limit]

    questions: list[EvalQuestion] = []
    for doc_id in doc_ids:
        card = service.get_summary_card(doc_id) or service.build_summary_card(doc_id, persist=False)
        questions.extend(build_questions_for_doc(service=service, doc_id=doc_id, title=card.title or doc_id))
    questions.extend(build_cross_doc_questions(service=service, doc_ids=doc_ids))

    dataset = EvalDataset(questions=dedupe_questions(questions))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(dataset.model_dump_json(indent=2), encoding="utf-8")
    print(f"wrote {len(dataset.questions)} questions -> {output}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate DocuMind-MM eval questions from indexed documents.")
    parser.add_argument("--output", default=str(settings.registry_dir / "eval_questions.json"))
    parser.add_argument("--doc-ids", nargs="*", default=[])
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--min-blocks", type=int, default=20)
    return parser.parse_args()


def build_questions_for_doc(service: DocuMindService, doc_id: str, title: str) -> list[EvalQuestion]:
    title_term = first_content_word(title)
    questions = [
        make_question(doc_id, "title", "这篇论文的标题是什么？", [title_term], top_k=5),
        make_question(doc_id, "abstract", "这篇论文的摘要核心观点是什么？", topic_terms(title), top_k=8),
        make_question(doc_id, "main_problem", "这篇论文主要研究什么问题？", topic_terms(title), top_k=8),
        make_question(doc_id, "method", "这篇论文提出的方法是什么？", method_terms(title), top_k=8),
        make_question(doc_id, "method_components", "这篇论文的方法由哪些关键组件组成？", method_terms(title), top_k=8),
        make_question(doc_id, "contribution", "这篇论文的核心贡献是什么？", topic_terms(title), top_k=8),
        make_question(doc_id, "experiments", "这篇论文的实验设置是什么？包括模型、数据集和对比方法。", metric_terms(title), top_k=8),
        make_question(doc_id, "datasets", "这篇论文用了哪些数据集或评测指标？", metric_terms(title), top_k=8),
        make_question(doc_id, "baselines", "这篇论文和哪些 baseline 方法进行了比较？", baseline_terms(title), top_k=8),
        make_question(doc_id, "main_results", "这篇论文的主要实验结果是什么？", metric_terms(title), top_k=8),
        make_question(doc_id, "ablation", "消融实验验证了哪些组件有效？", ["ablation"], top_k=8),
        make_question(doc_id, "efficiency", "这篇论文是否分析了推理时间或显存开销？结论是什么？", ["inference time", "memory"], top_k=8),
        make_question(doc_id, "limitations", "这篇论文提到的局限是什么？", ["limitations"], top_k=8),
        make_question(doc_id, "failure_cases", "这篇论文展示了哪些失败案例？", ["failure cases"], top_k=8),
    ]
    blocks = service.text_index.get_doc_blocks(doc_id=doc_id, limit=None)
    table_blocks = [block for block in blocks if "<table" in block.text.lower()]
    figure_blocks = [
        block
        for block in blocks
        if block.text.lower().lstrip().startswith(("figure ", "fig. "))
    ]

    for index, block in enumerate(table_blocks[:6], start=1):
        metric = metric_hint(block.text) or "指标"
        table_terms = important_terms(block.text, fallback=[metric] if metric != "指标" else [])
        questions.append(
            EvalQuestion(
                question_id=f"{doc_id}_table_{index}_describe",
                question=f"第 {index} 个表格主要比较了什么？",
                doc_ids=[doc_id],
                mode="multi-hybrid",
                top_k=8,
                expected_doc_ids=[doc_id],
                expected_terms=table_terms,
            )
        )
        questions.append(
            EvalQuestion(
                question_id=f"{doc_id}_table_{index}",
                question=f"表格中 {metric} 最高的是谁？",
                doc_ids=[doc_id],
                mode="multi-hybrid",
                top_k=8,
                expected_doc_ids=[doc_id],
                expected_terms=[metric] if metric != "指标" else [],
            )
        )
        comparison = comparison_terms(block.text)
        if comparison and metric != "指标":
            left, right = comparison
            questions.append(
                EvalQuestion(
                    question_id=f"{doc_id}_table_{index}_compare_{left}_vs_{right}",
                    question=f"表格中 {left} 相比 {right} 在 {metric} 上提升多少？",
                    doc_ids=[doc_id],
                    mode="multi-hybrid",
                    top_k=8,
                    expected_doc_ids=[doc_id],
                    expected_terms=[metric, left, right],
                )
            )

    for index, block in enumerate(figure_blocks[:8], start=1):
        figure_name = block.text.split(".", 1)[0][:32]
        questions.append(
            EvalQuestion(
                question_id=f"{doc_id}_figure_{index}",
                question=f"{figure_name} 说明了什么？",
                doc_ids=[doc_id],
                mode="multi-hybrid",
                top_k=8,
                expected_doc_ids=[doc_id],
                expected_terms=important_terms(block.text),
            )
        )

    for section in section_questions(blocks, doc_id):
        questions.append(section)

    topic = best_topic_from_blocks(blocks)
    if topic:
        questions.append(
            EvalQuestion(
                question_id=f"{doc_id}_router_{safe_id(topic)}",
                question=f"哪篇论文讨论 {topic}？请说明它的主要思路。",
                mode="multi-hybrid",
                top_k=8,
                expected_doc_ids=[doc_id],
                expected_terms=[topic],
            )
        )
    return questions


def make_question(doc_id: str, suffix: str, question: str, expected_terms: list[str], top_k: int = 5) -> EvalQuestion:
    return EvalQuestion(
        question_id=f"{doc_id}_{suffix}",
        question=question,
        doc_ids=[doc_id],
        mode="multi-hybrid",
        top_k=top_k,
        expected_doc_ids=[doc_id],
        expected_terms=expected_terms[:3],
    )


def build_cross_doc_questions(service: DocuMindService, doc_ids: list[str]) -> list[EvalQuestion]:
    if len(doc_ids) < 2:
        return []
    return [
        EvalQuestion(
            question_id="cross_doc_compare_methods_datasets_limitations",
            question="比较这些论文的方法、数据集、指标和局限。",
            doc_ids=doc_ids[:4],
            mode="multi-hybrid",
            top_k=8,
            expected_doc_ids=doc_ids[:2],
            expected_terms=[],
        ),
        EvalQuestion(
            question_id="cross_doc_find_most_relevant_diffusion_transformer",
            question="哪几篇论文和 diffusion transformer 或 text-to-image generation 最相关？分别讲什么？",
            mode="multi-hybrid",
            top_k=8,
            expected_doc_ids=doc_ids[:1],
            expected_terms=["diffusion"],
        ),
    ]


def first_content_word(title: str) -> str:
    for token in title.replace("-", " ").split():
        cleaned = "".join(char for char in token if char.isalnum())
        if len(cleaned) >= 4:
            return cleaned
    return title[:8]


def topic_terms(title: str) -> list[str]:
    lower = title.lower()
    terms = []
    for term in [
        "token geometry",
        "semantic binding",
        "prompt forgetting",
        "prompt reinjection",
        "cross-modal",
        "diffusion transformer",
        "text-to-image",
        "image editing",
        "MMDiT",
    ]:
        if term.lower() in lower:
            terms.append(term)
    return terms or [first_content_word(title)]


def method_terms(title: str) -> list[str]:
    lower = title.lower()
    terms = []
    for term in ["TokeBi", "ToMe", "Prompt Reinjection", "Split-Text", "Attention Guidance", "MMDiT"]:
        if term.lower() in lower:
            terms.append(term)
    return terms or topic_terms(title)


def baseline_terms(title: str) -> list[str]:
    return ["SDXL", "ToMe", "Magnet"]


def metric_terms(title: str) -> list[str]:
    return ["GenEval", "VIEScore", "BLIP-VQA"]


def metric_hint(text: str) -> str | None:
    lower = text.lower()
    for metric in ["GenEval", "VIEScore", "VQAScore", "CIC", "BLIP-VQA"]:
        if metric.lower() in lower:
            return metric
    return None


def comparison_terms(text: str) -> tuple[str, str] | None:
    lower = text.lower()
    known = ["TokeBi", "SDXL", "PixArt", "PlayG", "ToMe", "Magnet", "SynGen", "StructureDiff", "A&E"]
    found = [term for term in known if term.lower() in lower]
    if "tokebi" in lower and "sdxl" in lower:
        return "TokeBi", "SDXL"
    if len(found) >= 2:
        return found[0], found[1]
    return None


def important_terms(text: str, fallback: list[str] | None = None) -> list[str]:
    candidates = [
        "TokeBi",
        "CAPO",
        "ATM",
        "GenEval",
        "VIEScore",
        "VQAScore",
        "BLIP-VQA",
        "CIC",
        "SDXL",
        "PixArt",
        "PlayGround",
        "semantic binding",
        "token geometry",
        "cross-attention",
        "T2I-CompBench",
        "3×3",
        "inference time",
        "memory",
        "limitations",
        "failure cases",
    ]
    lower = text.lower()
    terms = [term for term in candidates if term.lower() in lower]
    return (terms or fallback or [])[:3]


def section_questions(blocks, doc_id: str) -> list[EvalQuestion]:
    section_map = [
        (
            "intro_geometry",
            ("geometrical properties", "token geometry", "geometric properties"),
            "论文如何解释 token embedding 几何性质和 semantic binding 的关系？",
            ["token geometry", "semantic binding"],
        ),
        (
            "capo",
            ("capo", "causality-aware projection"),
            "CAPO 组件的作用是什么？",
            ["CAPO", "angular distance"],
        ),
        (
            "atm",
            ("adaptive token mixing", "atm"),
            "ATM 组件的作用是什么？",
            ["ATM", "latent"],
        ),
        (
            "metrics_detail",
            ("evaluation metric", "blip-vqa", "vqascore", "viescore"),
            "BLIP-VQA、VQAScore、VIEScore 分别用于评估什么？",
            ["BLIP-VQA", "VQAScore", "VIEScore"],
        ),
        (
            "dataset_detail",
            ("t2i-compbench", "geneval dataset", "3×3 prompts"),
            "T2I-CompBench、GenEval 和 3×3 prompts 数据集分别是什么？",
            ["T2I-CompBench", "GenEval", "3×3"],
        ),
        (
            "user_study",
            ("user study", "human evaluation"),
            "这篇论文的人类评测如何设计，结论是什么？",
            ["user study", "semantic alignment"],
        ),
        (
            "risk",
            ("risks of misuse", "misleading images"),
            "论文提到了哪些潜在风险或负面影响？",
            ["misuse", "misleading images"],
        ),
    ]
    joined = "\n".join(block.text for block in blocks).lower()
    questions: list[EvalQuestion] = []
    for suffix, needles, question, expected_terms in section_map:
        if any(needle in joined for needle in needles):
            questions.append(make_question(doc_id, suffix, question, expected_terms, top_k=8))
    return questions


def best_topic_from_blocks(blocks) -> str | None:
    text = "\n".join(block.text for block in blocks[:80]).lower()
    topics = [
        "token geometry",
        "semantic binding",
        "prompt forgetting",
        "prompt reinjection",
        "cross-modal interaction",
        "diffusion transformer",
        "text-to-image generation",
        "image editing",
        "MMDiT",
    ]
    for topic in topics:
        if topic.lower() in text:
            return topic
    return None


def safe_id(text: str) -> str:
    return "".join(char.lower() if char.isalnum() else "_" for char in text).strip("_")[:48]


def dedupe_questions(questions: list[EvalQuestion]) -> list[EvalQuestion]:
    seen: set[str] = set()
    deduped: list[EvalQuestion] = []
    for question in questions:
        if question.question_id in seen:
            continue
        seen.add(question.question_id)
        deduped.append(question)
    return deduped


if __name__ == "__main__":
    main()
