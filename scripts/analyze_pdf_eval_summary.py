from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent


def main() -> None:
    report = build_report()
    output = ROOT / "outputs" / "eval" / "pdf_eval_analysis.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    print(output)


def build_report() -> str:
    pdfs = sorted((ROOT / "pdf").rglob("*.pdf"))
    root_pdfs = [path for path in pdfs if path.parent == ROOT / "pdf"]
    iclr_pdfs = [path for path in pdfs if (ROOT / "pdf" / "26iclr") in path.parents]
    documents = load_json(ROOT / "data" / "registry" / "documents.json", default={})
    core_questions = load_questions(ROOT / "data" / "registry" / "eval_questions.json")
    iclr_questions = load_questions(ROOT / "data" / "registry" / "eval_questions_iclr26_700.json")
    summaries = load_eval_summaries()
    best_core = load_json(
        ROOT / "outputs" / "eval" / "core_gen_222_byaldi_gpu_bge_cpu_qwen3_gpu_ollama_gpu_summary.json",
        default={},
    )
    retrieval_core = load_json(
        ROOT / "outputs" / "eval" / "core_222_byaldi_bge_qwen3_retrieval_summary.json",
        default={},
    )
    lexical_core = load_json(
        ROOT / "outputs" / "eval" / "full_222_bge_text_lexical_summary.json",
        default={},
    )
    iclr_retrieval = load_json(
        ROOT / "outputs" / "eval" / "iclr26_700_mineru_retrieval_summary.json",
        default={},
    )
    iclr_docs = [
        payload
        for doc_id, payload in documents.items()
        if doc_id.startswith("iclr26_")
        and isinstance(payload.get("block_count"), int)
        and payload.get("block_count", 0) > 0
    ]
    iclr_block_count = sum(item.get("block_count", 0) for item in iclr_docs)
    iclr_page_count = sum(item.get("page_count", 0) for item in iclr_docs)
    iclr_visual_page_count = sum(item.get("visual_index_count", 0) for item in iclr_docs)

    lines = [
        "# PDF 评测集汇总与效果分析",
        "",
        "## 1. PDF 覆盖范围",
        "",
        f"- `pdf/` 下共有 {len(pdfs)} 篇 PDF。",
        f"- 根目录核心论文：{len(root_pdfs)} 篇，当前已有索引与真实生成评测结果。",
        f"- `pdf/26iclr/` 扩展论文：{len(iclr_pdfs)} 篇，已完成 MinerU 解析与索引，共 {iclr_block_count} 个文本/表格块、{iclr_page_count} 页、{iclr_visual_page_count} 个视觉页索引，并完成 700 条 retrieval-only 评测。",
        "",
        "## 2. 评测集结构",
        "",
        dataset_row("核心多 PDF 评测集", ROOT / "data/registry/eval_questions.json", core_questions),
        dataset_row("ICLR26 扩展评测集", ROOT / "data/registry/eval_questions_iclr26_700.json", iclr_questions),
        "",
        "核心评测集覆盖标题、摘要、方法、组件、实验、数据集、baseline、主要结果、消融、效率、局限、失败案例、表格、图注、自动路由和少量跨文档对比。",
        "",
        "ICLR26 扩展评测集覆盖 17 篇图像生成/多模态相关论文，问题类型包括标题、摘要、研究问题、方法流程、训练目标、数据集、指标、表格证据、图注证据、主要结果、失败案例、局限性、效率、pairwise 跨文档对比、主题组跨文档对比和自动路由检索。",
        "",
        "## 3. 已有评测效果",
        "",
        "| 配置 | 问题数 | 错误数 | doc recall | answer term hit | citation hit | 平均延迟 | 说明 |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
        summary_row("BGE + Byaldi + Qwen3，检索-only", retrieval_core, "只验证检索、路由和引用链路，不调用生成模型"),
        summary_row("BGE + lexical reranker，文本/弱重排基线", lexical_core, "用于对比 Qwen3 reranker 与视觉检索链路收益"),
        summary_row("BGE + Byaldi + Qwen3 + Ollama，真实生成", best_core, "当前最完整主链路，包含真实答案生成"),
        summary_row("ICLR26 MinerU 索引，retrieval-only", iclr_retrieval, "17 篇扩展论文的 700 条检索/路由评测；当前默认环境为 mock embedding/mock visual index，不代表最终 BGE/Byaldi 主链路效果"),
        "",
        "Tome 单文档/混合检索小集的历史结果显示，`hybrid` 相比 `text-rag` 对表格和图注问题更稳定：例如 `tome_lexical_reranker` 中 hybrid expected hit 为 1.00，text-rag 为 0.95；visual page hit 从 0 提升到 0.95。",
        "",
        "## 4. 关键结论",
        "",
        "- 文档路由稳定：核心 222 条真实生成评测中 `doc recall=98.65%`，说明多文档路由大多数情况下能命中目标论文。",
        "- 引用链路稳定：核心 222 条真实生成评测中 `citation hit=100%`，所有答案都能返回文档/页码/块级引用。",
        "- 生成答案可用但仍受 term exact match 影响：真实生成 `answer term hit=83.33%`，高于检索-only 的 69.82% 和 lexical 基线的 50.45%；未命中不一定代表答案错误，部分是中文转述导致关键词精确匹配失败。",
        "- 视觉检索对表格/图注类问题有明显价值：历史小集里 hybrid 的 visual page hit 和 evidence hit 明显高于纯文本检索，说明 Byaldi/ColQwen2 页级视觉召回能补充 BGE 对复杂版面的不足。",
        "- 完整生成链路代价较高：核心 222 条真实生成平均延迟约 13.96s；检索-only 平均约 0.57s，说明生成模型是主要耗时来源。",
        "- ICLR26 扩展集已完成 700 条 retrieval-only 评测：0 error、doc recall 96.29%、citation hit 100%、平均延迟 0.285s；该结果验证了 17 篇论文索引、路由和引用链路已跑通，但默认环境为 mock embedding/mock visual index，不能直接等同于 BGE/Byaldi 多模态主链路效果。",
        "",
        "## 5. 当前未完成项与处理建议",
        "",
        "- MinerU pipeline 模型已通过 ModelScope 下载并配置到 `/home/zrr/mineru.json`，`pdf/26iclr/` 17 篇 PDF 已完成解析和索引。",
        "- ICLR26 的 700 条已完成 retrieval-only 评测；若要写“真实生成”指标，需要启动 Ollama 后再跑不带 `--retrieval-only` 的评测。",
        "- 若要和核心 222 条主链路保持一致，需要用 BGE/Qwen3 reranker/Byaldi 环境重建或迁移索引后再跑 700 条评测；当前 ICLR26 700 条结果来自默认 mock embedding/mock visual index 环境，适合作为索引和路由基线。",
        "",
        "## 6. Project Summary",
        "",
        "```text",
        "构建核心 6 篇论文、222 条问题的真实生成评测集，并扩展 17 篇 ICLR26 图像生成/多模态论文、700 条问题的复杂评测集，覆盖标题、摘要、方法、表格、图注、实验结果、局限性和跨文档对比；核心主链路在 222 条真实生成评测上达到 0 error、文档召回率 98.65%、答案关键词命中率 83.33%、证据引用命中率 100%，ICLR26 扩展集 700 条 retrieval-only 评测达到 0 error、文档召回率 96.29%、证据引用命中率 100%。",
        "```",
        "",
        "## 7. 已索引文档状态",
        "",
        "| doc_id | 文件 | blocks | pages | 状态 |",
        "|---|---|---:|---:|---|",
        *document_rows(documents),
        "",
        "## 8. 已发现评测输出文件",
        "",
        *summary_file_rows(summaries),
        "",
    ]
    return "\n".join(lines)


def dataset_row(name: str, path: Path, questions: list[dict]) -> str:
    single = sum(1 for item in questions if item.get("doc_ids") and len(item["doc_ids"]) == 1)
    cross_explicit = sum(1 for item in questions if item.get("doc_ids") and len(item["doc_ids"]) > 1)
    router = sum(1 for item in questions if not item.get("doc_ids"))
    docs = sorted({doc_id for item in questions for doc_id in item.get("expected_doc_ids", [])})
    return (
        f"- {name}: `{path.relative_to(ROOT)}`，共 {len(questions)} 条，"
        f"单文档 {single} 条，显式跨文档 {cross_explicit} 条，自动路由 {router} 条，覆盖 {len(docs)} 个 expected doc。"
    )


def summary_row(name: str, summary: dict, note: str) -> str:
    if not summary:
        return f"| {name} | - | - | - | - | - | - | 未找到结果 |"
    return (
        f"| {name} | {summary.get('total', '-')} | {summary.get('errors', 0)} | "
        f"{fmt_rate(summary.get('doc_recall_rate'))} | {fmt_rate(summary.get('answer_term_rate'))} | "
        f"{fmt_rate(summary.get('citation_hit_rate'))} | {summary.get('avg_latency_sec', '-')}s | {note} |"
    )


def document_rows(documents: dict) -> list[str]:
    rows = []
    for doc_id, payload in sorted(documents.items()):
        blocks = payload.get("block_count")
        pages = payload.get("page_count")
        status = "ready" if isinstance(blocks, int) and blocks > 0 else "not ready"
        rows.append(
            f"| `{doc_id}` | {payload.get('filename', '')} | {blocks if blocks is not None else '-'} | {pages if pages is not None else '-'} | {status} |"
        )
    return rows


def summary_file_rows(summaries: list[tuple[Path, dict]]) -> list[str]:
    rows = ["| 文件 | total | doc recall | answer term | citation | latency |", "|---|---:|---:|---:|---:|---:|"]
    for path, summary in summaries:
        rows.append(
            f"| `{path.relative_to(ROOT)}` | {summary.get('total', '-')} | {fmt_rate(summary.get('doc_recall_rate'))} | "
            f"{fmt_rate(summary.get('answer_term_rate'))} | {fmt_rate(summary.get('citation_hit_rate'))} | {summary.get('avg_latency_sec', '-')}s |"
        )
    return rows


def load_eval_summaries() -> list[tuple[Path, dict]]:
    paths = sorted((ROOT / "outputs" / "eval").glob("*_summary.json"))
    summaries = []
    for path in paths:
        payload = load_json(path, default={})
        if isinstance(payload, dict) and "total" in payload:
            summaries.append((path, payload))
    return summaries


def load_questions(path: Path) -> list[dict]:
    payload = load_json(path, default={"questions": []})
    return payload.get("questions", [])


def load_json(path: Path, default):
    if not path.exists():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def fmt_rate(value) -> str:
    if value is None:
        return "-"
    return f"{float(value) * 100:.2f}%"


if __name__ == "__main__":
    main()
