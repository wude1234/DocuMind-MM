from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path

import fitz


DEFAULT_TOTAL = 700


@dataclass(frozen=True)
class PaperProfile:
    doc_id: str
    path: Path
    filename: str
    title_cn: str
    title_en: str
    short_name: str
    pages: int
    abstract_terms: list[str]
    method_terms: list[str]
    metric_terms: list[str]
    dataset_terms: list[str]
    figure_terms: list[str]
    table_terms: list[str]
    topic_terms: list[str]


def main() -> None:
    args = parse_args()
    pdf_dir = Path(args.pdf_dir).expanduser().resolve()
    output = Path(args.output).expanduser().resolve()
    profiles = build_profiles(pdf_dir=pdf_dir, prefix=args.doc_id_prefix)
    if not profiles:
        raise SystemExit(f"No PDFs found under {pdf_dir}")

    questions = build_dataset(profiles=profiles, total=args.total)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps({"questions": questions}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print_summary(questions=questions, profiles=profiles, output=output)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate a 700-question EvalDataset for the ICLR26 multimodal PDF set."
    )
    parser.add_argument("--pdf-dir", default="pdf/26iclr")
    parser.add_argument("--output", default="data/registry/eval_questions_iclr26_700.json")
    parser.add_argument("--doc-id-prefix", default="iclr26")
    parser.add_argument("--total", type=int, default=DEFAULT_TOTAL)
    return parser.parse_args()


def build_profiles(pdf_dir: Path, prefix: str) -> list[PaperProfile]:
    profiles: list[PaperProfile] = []
    for path in sorted(pdf_dir.glob("*.pdf")):
        doc = fitz.open(path)
        page_texts = [page.get_text("text") for page in doc]
        full_text = "\n".join(page_texts)
        first_pages = "\n".join(page_texts[:2])
        title_cn = path.stem
        title_en = extract_title(first_pages) or english_from_filename(path.stem) or title_cn
        short_name = extract_short_name(path.stem, title_en)
        abstract_text = extract_abstract(first_pages)
        profiles.append(
            PaperProfile(
                doc_id=make_doc_id(path, prefix=prefix),
                path=path,
                filename=path.name,
                title_cn=title_cn,
                title_en=title_en,
                short_name=short_name,
                pages=len(doc),
                abstract_terms=terms_from_text(abstract_text or first_pages, limit=8),
                method_terms=method_terms(title_cn, title_en, full_text),
                metric_terms=known_terms(full_text, METRICS, limit=8),
                dataset_terms=known_terms(full_text, DATASETS, limit=8),
                figure_terms=extract_caption_terms(full_text, "figure", limit=8),
                table_terms=extract_caption_terms(full_text, "table", limit=8),
                topic_terms=topic_terms(title_cn, title_en, full_text),
            )
        )
    return profiles


def build_dataset(profiles: list[PaperProfile], total: int) -> list[dict]:
    single_target = min(total, len(profiles) * 18)
    single_questions = build_single_doc_questions(profiles, target=single_target)
    remaining = max(0, total - len(single_questions))
    router_target = min(96, max(0, remaining // 4))
    cross_questions = build_cross_doc_questions(profiles, target=max(0, remaining - router_target))
    router_questions = build_extra_router_questions(
        profiles=profiles,
        target=router_target,
        offset=len(single_questions) + len(cross_questions),
    )
    questions = dedupe_questions([*single_questions, *cross_questions, *router_questions])
    if len(questions) < total:
        questions.extend(
            build_extra_router_questions(
                profiles=profiles,
                target=total - len(questions),
                offset=len(questions),
            )
        )
    questions = dedupe_questions(questions)[:total]
    return questions


def build_single_doc_questions(profiles: list[PaperProfile], target: int) -> list[dict]:
    questions: list[dict] = []
    templates = [
        ("title", "这篇论文的标题是什么？", "title"),
        ("abstract", "这篇论文的摘要核心观点是什么？", "abstract"),
        ("problem", "这篇论文主要解决什么问题？", "topic"),
        ("motivation", "这篇论文提出方法的动机是什么？", "topic"),
        ("method", "这篇论文提出的核心方法是什么？", "method"),
        ("components", "这篇论文的方法由哪些关键组件或阶段组成？", "method"),
        ("pipeline", "请概括这篇论文从输入到输出的整体流程。", "method"),
        ("model_arch", "这篇论文是否改动了模型结构或推理流程？具体改动是什么？", "method"),
        ("training", "这篇论文是否涉及训练目标、偏好优化或强化学习？具体怎么做？", "method"),
        ("data", "这篇论文使用了哪些数据集、提示集合或评测任务？", "dataset"),
        ("metrics", "这篇论文使用了哪些评价指标？这些指标分别衡量什么？", "metric"),
        ("experiments", "这篇论文的实验设置是什么？包括模型、数据集、指标和对比方法。", "metric"),
        ("main_results", "这篇论文的主要实验结果是什么？哪些指标提升最明显？", "metric"),
        ("ablation", "这篇论文的消融实验验证了哪些组件有效？", "method"),
        ("table_summary", "这篇论文的表格主要报告了哪些对比结果？", "table"),
        ("table_metric", "表格中最关键的性能指标是什么？哪些方法或设置表现最好？", "table_metric"),
        ("figure_summary", "这篇论文的主要图示或可视化案例说明了什么？", "figure"),
        ("figure_failure", "图示或案例中是否展示了失败模式或边界情况？", "figure"),
        ("limitations", "这篇论文提到的局限性是什么？", "limitation"),
        ("failure_cases", "这篇论文展示或讨论了哪些失败案例？", "limitation"),
        ("efficiency", "这篇论文是否讨论推理速度、训练成本或显存开销？结论是什么？", "efficiency"),
        ("generalization", "这篇论文如何证明方法的泛化能力？", "dataset"),
        ("comparison", "这篇论文和已有方法相比主要优势在哪里？", "method"),
        ("application", "这篇论文适合解决哪些图像生成或编辑应用场景？", "topic"),
    ]
    per_doc = max(1, target // len(profiles))
    extra = target % len(profiles)
    for index, profile in enumerate(profiles):
        count = per_doc + (1 if index < extra else 0)
        for suffix, text, kind in templates[:count]:
            questions.append(single_question(profile, suffix, text, kind))
    return questions[:target]


def build_cross_doc_questions(profiles: list[PaperProfile], target: int) -> list[dict]:
    questions: list[dict] = []
    pair_templates = [
        ("method_compare", "比较《{a}》和《{b}》的核心方法差异：它们分别改进了图像生成流程的哪一部分？"),
        ("task_compare", "比较《{a}》和《{b}》关注的任务场景、输入条件和输出目标。"),
        ("experiment_compare", "比较《{a}》和《{b}》的实验设置：数据集、指标和 baseline 有哪些不同？"),
        ("result_compare", "比较《{a}》和《{b}》的主要实验结果，哪篇更强调定量指标，哪篇更强调可视化案例？"),
        ("limitation_compare", "比较《{a}》和《{b}》的局限性和失败案例，哪些问题仍未解决？"),
        ("table_compare", "对比《{a}》和《{b}》中的表格证据：它们分别用什么指标证明方法有效？"),
        ("figure_compare", "对比《{a}》和《{b}》中的图示证据：可视化结果分别想证明什么？"),
        ("personalization_compare", "如果关注个性化或身份一致性，《{a}》和《{b}》哪个更相关？请基于证据说明。"),
        ("control_compare", "如果关注可控生成或条件控制，《{a}》和《{b}》的技术路线有什么不同？"),
        ("retrieval_compare", "如果关注检索增强或参考图像利用，《{a}》和《{b}》哪篇更相关？为什么？"),
    ]
    for pair_index, (left, right) in enumerate(combinations(profiles, 2), start=1):
        for suffix, template in pair_templates:
            questions.append(
                cross_question(
                    question_id=f"iclr26_cross_pair_{pair_index:03d}_{suffix}",
                    question=template.format(a=left.short_name, b=right.short_name),
                    doc_ids=[left.doc_id, right.doc_id],
                    expected_doc_ids=[left.doc_id, right.doc_id],
                    expected_terms=merge_terms(left, right, limit=4),
                    top_k=10,
                )
            )
            if len(questions) >= target:
                return questions

    group_templates = [
        ("theme_personalization", "哪些论文讨论个性化文本到图像生成、身份保持或概念解耦？请比较它们的方法和证据。"),
        ("theme_control", "哪些论文关注可控生成、多条件控制或布局到图像？请比较输入条件、控制方式和实验结果。"),
        ("theme_editing", "哪些论文更接近图像编辑或统一多模态编辑？请比较它们的模型设计和可视化证据。"),
        ("theme_rag", "哪些论文使用检索、参考图像或外部记忆来提升生成质量？请比较检索对象和动态选择策略。"),
        ("theme_reasoning", "哪些论文把推理、再提示、智能体或结构化推理用于图像生成？请比较它们的流程。"),
        ("theme_dpo_rl", "哪些论文使用偏好优化、强化学习或对齐目标？请比较训练信号和评测方式。"),
        ("theme_semantic_leakage", "哪些论文处理语义泄漏、概念耦合或属性绑定问题？请比较问题定义和解决策略。"),
        ("theme_metrics", "跨这些论文看，常见的评测指标有哪些？不同论文分别用它们衡量什么能力？"),
        ("theme_tables", "请找出多篇论文中的表格证据，比较它们如何证明方法优于 baseline。"),
        ("theme_figures", "请找出多篇论文中的图注或可视化证据，比较它们展示的生成质量差异。"),
        ("theme_failures", "哪些论文讨论失败案例或局限性？请按问题类型归纳。"),
        ("theme_efficiency", "哪些论文关注推理效率、训练成本或无需训练？请比较它们的效率论证。"),
    ]
    topic_groups = make_topic_groups(profiles)
    group_round = 0
    while len(questions) < target:
        for suffix, template in group_templates:
            group = topic_groups[group_round % len(topic_groups)]
            questions.append(
                cross_question(
                    question_id=f"iclr26_cross_group_{group_round:03d}_{suffix}",
                    question=template,
                    doc_ids=[profile.doc_id for profile in group],
                    expected_doc_ids=[profile.doc_id for profile in group[:2]],
                    expected_terms=merge_many_terms(group, limit=5),
                    top_k=12,
                )
            )
            if len(questions) >= target:
                break
        group_round += 1
    return questions[:target]


def build_extra_router_questions(profiles: list[PaperProfile], target: int, offset: int) -> list[dict]:
    templates = [
        "哪几篇论文最适合回答“{topic}”相关问题？请给出证据页中的方法或实验依据。",
        "如果我要研究“{topic}”，应该优先读哪些论文？请按任务和方法差异比较。",
        "请从这些论文中找出与“{topic}”最相关的工作，并说明它们的关键结果。",
        "哪些论文在表格或图示中提供了“{topic}”相关证据？请跨文档比较。",
    ]
    topics = sorted({term for profile in profiles for term in profile.topic_terms + profile.method_terms})
    if not topics:
        topics = ["text-to-image generation", "personalization", "controllable generation"]
    questions = []
    for index in range(target):
        topic = topics[index % len(topics)]
        template = templates[index % len(templates)]
        expected = [profile.doc_id for profile in profiles if term_in_profile(topic, profile)][:3]
        if not expected:
            expected = [profiles[index % len(profiles)].doc_id]
        questions.append(
            cross_question(
                question_id=f"iclr26_cross_router_{offset + index:03d}_{safe_id(topic)}",
                question=template.format(topic=topic),
                doc_ids=None,
                expected_doc_ids=expected,
                expected_terms=[topic],
                top_k=12,
            )
        )
    return questions


def single_question(profile: PaperProfile, suffix: str, text: str, kind: str) -> dict:
    return {
        "question_id": f"{profile.doc_id}_{suffix}",
        "question": text,
        "doc_id": None,
        "doc_ids": [profile.doc_id],
        "mode": "multi-hybrid",
        "top_k": 8 if kind not in {"title", "abstract"} else 6,
        "expected_doc_ids": [profile.doc_id],
        "expected_terms": expected_terms(profile, kind),
    }


def cross_question(
    question_id: str,
    question: str,
    doc_ids: list[str] | None,
    expected_doc_ids: list[str],
    expected_terms: list[str],
    top_k: int,
) -> dict:
    return {
        "question_id": question_id,
        "question": question,
        "doc_id": None,
        "doc_ids": doc_ids,
        "mode": "multi-hybrid",
        "top_k": top_k,
        "expected_doc_ids": expected_doc_ids,
        "expected_terms": expected_terms,
    }


def expected_terms(profile: PaperProfile, kind: str) -> list[str]:
    if kind == "title":
        return [profile.short_name]
    if kind == "abstract":
        return profile.abstract_terms[:3] or profile.topic_terms[:3]
    if kind == "method":
        return profile.method_terms[:3] or profile.topic_terms[:3]
    if kind == "dataset":
        return profile.dataset_terms[:3] or profile.topic_terms[:2]
    if kind == "metric":
        return profile.metric_terms[:3] or profile.dataset_terms[:2]
    if kind == "table":
        return profile.table_terms[:3] or profile.metric_terms[:3]
    if kind == "table_metric":
        return (profile.metric_terms + profile.table_terms)[:3]
    if kind == "figure":
        return profile.figure_terms[:3] or profile.topic_terms[:2]
    if kind == "limitation":
        return ["limitation"] if "limitation" in profile.topic_terms else profile.topic_terms[:2]
    if kind == "efficiency":
        terms = [term for term in ["training-free", "inference", "efficiency", "runtime", "memory"] if term_in_profile(term, profile)]
        return terms[:3] or profile.method_terms[:2]
    return profile.topic_terms[:3] or profile.method_terms[:3]


def make_doc_id(pdf_path: Path, prefix: str = "") -> str:
    stem = pdf_path.stem.lower()
    slug = re.sub(r"[^a-z0-9]+", "_", stem).strip("_")
    slug = re.sub(r"_+", "_", slug)
    digest = hashlib.sha1(str(pdf_path.resolve()).encode("utf-8")).hexdigest()[:8]
    parts = [part for part in [prefix.strip("_"), slug[:80].strip("_"), digest] if part]
    return "_".join(parts) if parts else f"doc_{digest}"


def extract_title(text: str) -> str:
    lines = [clean_line(line) for line in text.splitlines()]
    lines = [line for line in lines if line and not is_header_noise(line)]
    for line in lines[:20]:
        if 8 <= len(line) <= 180 and looks_like_title(line):
            return line
    return lines[0] if lines else ""


def extract_abstract(text: str) -> str:
    normalized = re.sub(r"\s+", " ", text)
    match = re.search(r"\bAbstract\b[.:]?\s*(.+?)(?:\b1\s+Introduction\b|\bIntroduction\b)", normalized, re.I)
    if match:
        return match.group(1)[:2500]
    return normalized[:2500]


def extract_short_name(filename_stem: str, title: str) -> str:
    head = filename_stem.split("：", 1)[0].strip()
    if head and re.search(r"[A-Za-z0-9]", head):
        return head
    match = re.match(r"([A-Z][A-Za-z0-9-]{2,})", title)
    if match:
        return match.group(1)
    return head or title[:32]


def english_from_filename(stem: str) -> str:
    return stem.split("：", 1)[0].strip()


def clean_line(line: str) -> str:
    return re.sub(r"\s+", " ", line).strip()


def is_header_noise(line: str) -> bool:
    lower = line.lower()
    return (
        "published as a conference paper" in lower
        or "under review" in lower
        or lower.startswith("anonymous")
        or lower.startswith("arxiv")
        or line.isdigit()
    )


def looks_like_title(line: str) -> bool:
    lower = line.lower()
    if any(word in lower for word in ["abstract", "introduction", "appendix", "references"]):
        return False
    return sum(char.isalpha() for char in line) >= 8


def terms_from_text(text: str, limit: int) -> list[str]:
    found = []
    for term in IMPORTANT_TERMS:
        if re.search(re.escape(term), text, re.I):
            found.append(term)
    if len(found) >= limit:
        return found[:limit]
    tokens = re.findall(r"\b[A-Z][A-Za-z0-9-]{2,}\b", text)
    for token in tokens:
        if token not in found and token.lower() not in STOPWORDS:
            found.append(token)
        if len(found) >= limit:
            break
    return found[:limit]


def known_terms(text: str, terms: list[str], limit: int) -> list[str]:
    return [term for term in terms if re.search(re.escape(term), text, re.I)][:limit]


def method_terms(title_cn: str, title_en: str, text: str) -> list[str]:
    terms = []
    for item in METHOD_TERMS:
        haystack = "\n".join([title_cn, title_en, text[:12000]])
        if re.search(re.escape(item), haystack, re.I):
            terms.append(item)
    short = extract_short_name(title_cn, title_en)
    if short and short not in terms:
        terms.insert(0, short)
    return terms[:8]


def topic_terms(title_cn: str, title_en: str, text: str) -> list[str]:
    haystack = "\n".join([title_cn, title_en, text[:16000]])
    terms = [term for term in TOPIC_TERMS if re.search(re.escape(term), haystack, re.I)]
    if "limitation" in text.lower() and "limitation" not in terms:
        terms.append("limitation")
    return terms[:10]


def extract_caption_terms(text: str, kind: str, limit: int) -> list[str]:
    pattern = r"(?:Figure|Fig\.)\s*\d+[^.\n]*(?:\.[^\n]*)?" if kind == "figure" else r"Table\s*\d+[^.\n]*(?:\.[^\n]*)?"
    captions = re.findall(pattern, text, re.I)
    terms = []
    for caption in captions[:12]:
        terms.extend(terms_from_text(caption, limit=4))
    return unique(terms)[:limit]


def merge_terms(left: PaperProfile, right: PaperProfile, limit: int) -> list[str]:
    return unique(
        [
            left.short_name,
            right.short_name,
            *left.method_terms[:2],
            *right.method_terms[:2],
            *left.topic_terms[:2],
            *right.topic_terms[:2],
        ]
    )[:limit]


def merge_many_terms(profiles: list[PaperProfile], limit: int) -> list[str]:
    terms = []
    for profile in profiles:
        terms.extend([profile.short_name, *profile.topic_terms[:2], *profile.method_terms[:1]])
    return unique(terms)[:limit]


def make_topic_groups(profiles: list[PaperProfile]) -> list[list[PaperProfile]]:
    keyword_groups = [
        ["personalization", "identity", "customization", "textual inversion", "concept"],
        ["control", "condition", "layout", "pose", "multi-condition", "ControlNet"],
        ["retrieval", "reference", "RAG", "memory"],
        ["editing", "multimodal", "designer", "painter"],
        ["reasoning", "prompt", "agent", "reinforcement"],
        ["semantic", "leakage", "coupling", "emotion"],
    ]
    groups: list[list[PaperProfile]] = []
    for keywords in keyword_groups:
        group = [
            profile
            for profile in profiles
            if any(term_in_profile(keyword, profile) for keyword in keywords)
        ][:5]
        if len(group) >= 2:
            groups.append(group)
    if not groups:
        groups.append(profiles[: min(5, len(profiles))])
    for index in range(0, len(profiles), 4):
        group = profiles[index : index + 4]
        if len(group) >= 2:
            groups.append(group)
    return groups


def term_in_profile(term: str, profile: PaperProfile) -> bool:
    haystack = " ".join(
        [
            profile.title_cn,
            profile.title_en,
            profile.short_name,
            *profile.abstract_terms,
            *profile.method_terms,
            *profile.metric_terms,
            *profile.dataset_terms,
            *profile.figure_terms,
            *profile.table_terms,
            *profile.topic_terms,
        ]
    ).lower()
    return term.lower() in haystack


def dedupe_questions(questions: list[dict]) -> list[dict]:
    seen = set()
    deduped = []
    for question in questions:
        key = question["question_id"]
        if key in seen:
            continue
        seen.add(key)
        deduped.append(question)
    return deduped


def safe_id(text: str) -> str:
    value = re.sub(r"[^a-zA-Z0-9]+", "_", text).strip("_").lower()
    return value[:48] or "topic"


def unique(items: list[str]) -> list[str]:
    result = []
    seen = set()
    for item in items:
        item = item.strip()
        lowered = item.lower()
        if not item or lowered in seen:
            continue
        seen.add(lowered)
        result.append(item)
    return result


def print_summary(questions: list[dict], profiles: list[PaperProfile], output: Path) -> None:
    cross = sum(1 for item in questions if not item.get("doc_ids") or len(item.get("doc_ids") or []) > 1)
    auto_router = sum(1 for item in questions if not item.get("doc_ids"))
    single = len(questions) - cross
    print(f"wrote {len(questions)} questions -> {output}")
    print(f"papers={len(profiles)} single_doc={single} cross_doc={cross} auto_router={auto_router}")
    print("doc_ids:")
    for profile in profiles:
        print(f"  {profile.doc_id}\t{profile.filename}")


IMPORTANT_TERMS = [
    "text-to-image",
    "image generation",
    "personalization",
    "customization",
    "identity",
    "ID consistency",
    "controllable generation",
    "multi-condition",
    "layout-to-image",
    "reference-guided",
    "retrieval",
    "semantic leakage",
    "concept coupling",
    "preference optimization",
    "reinforcement learning",
    "diffusion",
    "discrete diffusion",
    "multimodal",
    "image editing",
    "visual reasoning",
    "agent",
    "ablation",
    "limitation",
    "failure",
]

METHOD_TERMS = [
    "2ACCORD",
    "BideDPO",
    "CoDi",
    "CoEmoGen",
    "Cross-ControlNet",
    "DeLeaker",
    "Draw-in-Mind",
    "I-DRUID",
    "ImageRAG",
    "Muddit",
    "PixelCraft",
    "RePrompt",
    "SIGMA-Gen",
    "WithAnyone",
    "ControlNet",
    "DPO",
    "reinforcement learning",
    "context learning",
    "textual inversion",
    "retrieval",
    "regularization",
    "reweighting",
    "disentangled representation",
    "discrete diffusion",
    "multi-agent",
]

TOPIC_TERMS = [
    "text-to-image",
    "image generation",
    "personalization",
    "customization",
    "identity consistency",
    "subject consistency",
    "concept coupling",
    "semantic leakage",
    "emotion",
    "layout-to-image",
    "multi-condition",
    "controllable generation",
    "reference-guided",
    "retrieval",
    "image editing",
    "multimodal model",
    "visual reasoning",
    "prompt",
    "reinforcement learning",
    "diffusion",
    "discrete diffusion",
]

METRICS = [
    "CLIP",
    "DINO",
    "FID",
    "KID",
    "LPIPS",
    "SSIM",
    "PSNR",
    "ImageReward",
    "PickScore",
    "HPS",
    "GenEval",
    "T2I-CompBench",
    "VQAScore",
    "DreamBench",
    "FaceNet",
    "ArcFace",
    "identity similarity",
    "human evaluation",
    "user study",
]

DATASETS = [
    "COCO",
    "LAION",
    "DreamBench",
    "T2I-CompBench",
    "GenEval",
    "PartiPrompts",
    "DrawBench",
    "MS-COCO",
    "CelebA",
    "FFHQ",
    "ImageNet",
    "OpenImages",
]

STOPWORDS = {
    "the",
    "and",
    "for",
    "with",
    "from",
    "this",
    "that",
    "our",
    "their",
    "using",
    "based",
}


if __name__ == "__main__":
    main()
