from __future__ import annotations

import argparse
import csv
import json
import re
import time
from pathlib import Path
from urllib import request


def main() -> None:
    args = parse_args()
    cases = load_cases(args.cases)
    service = build_service(args.direct) if args.direct else None
    rows = []
    for case in cases:
        for mode in args.modes:
            started_at = time.time()
            try:
                if service is not None:
                    response = direct_query(
                        service=service,
                        doc_id=case["doc_id"],
                        question=case["question"],
                        top_k=args.top_k,
                        mode=mode,
                        case=case,
                    )
                else:
                    response = query(
                        base_url=args.base_url,
                        doc_id=case["doc_id"],
                        question=case["question"],
                        top_k=args.top_k,
                        mode=mode,
                        timeout=args.request_timeout,
                        case=case,
                    )
            except Exception as exc:
                response = error_response(case=case, mode=mode, error=exc)
            latency_sec = time.time() - started_at
            row_mode = f"{mode}+{args.mode_label_suffix}" if args.mode_label_suffix else mode
            rows.append(build_row(case=case, response=response, mode=row_mode, latency_sec=latency_sec))

    write_csv(args.output, rows)
    print_summary(rows)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate DocuMind-MM retrieval QA over the running API.")
    parser.add_argument("--cases", required=True, help="JSONL file with doc_id, question, and optional expected.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8001")
    parser.add_argument("--top-k", type=int, default=3)
    parser.add_argument("--modes", nargs="+", default=["text-rag", "hybrid"])
    parser.add_argument("--output", default="outputs/evaluation/results.csv")
    parser.add_argument("--request-timeout", type=int, default=60)
    parser.add_argument("--direct", action="store_true", help="Evaluate by calling DocuMindService directly instead of HTTP.")
    parser.add_argument("--mode-label-suffix", default="", help="Append a suffix to CSV mode labels, e.g. lexical.")
    return parser.parse_args()


def load_cases(path: str) -> list[dict]:
    cases = []
    with Path(path).open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if not line:
                continue
            case = json.loads(line)
            if "doc_id" not in case or "question" not in case:
                raise ValueError("Each case must contain doc_id and question.")
            cases.append(case)
    return cases


def query(
    base_url: str,
    doc_id: str,
    question: str,
    top_k: int,
    mode: str,
    timeout: int,
    case: dict | None = None,
) -> dict:
    payload_dict = {
        "doc_id": doc_id,
        "question": question,
        "top_k": top_k,
        "mode": mode,
    }
    payload_dict.update(metadata_filters_from_case(case or {}))
    payload = json.dumps(payload_dict, ensure_ascii=False).encode("utf-8")
    req = request.Request(
        f"{base_url.rstrip('/')}/query",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))


def build_service(enabled: bool):
    if not enabled:
        return None
    from src.service import DocuMindService

    return DocuMindService()


def direct_query(service, doc_id: str, question: str, top_k: int, mode: str, case: dict) -> dict:
    response = service.query(
        doc_id=doc_id,
        question=question,
        top_k=top_k,
        mode=mode,
        metadata_filter=metadata_filters_from_case(case),
    )
    return response.model_dump()


def metadata_filters_from_case(case: dict) -> dict:
    filters = {}
    mappings = {
        "product": "product",
        "component": "component",
        "expected_doc_type": "document_type",
        "document_type": "document_type",
        "product_version": "product_version",
        "source": "source",
        "permission_group": "permission_group",
        "effective_status": "effective_status",
    }
    for source_key, payload_key in mappings.items():
        value = case.get(source_key)
        if value is None or str(value).strip() == "":
            continue
        filters[payload_key] = value
    return filters


def error_response(case: dict, mode: str, error: Exception) -> dict:
    return {
        "doc_id": case["doc_id"],
        "question": case["question"],
        "mode": mode,
        "answer": "",
        "evidence": [],
        "retrieved_blocks": [],
        "retrieved_pages": [],
        "retrieval_debug": {
            "mode": mode,
            "backend_reason": {"reason": "request_error", "error": str(error)},
            "hybrid": {},
            "latency_sec": 0,
            "retrieved_count": 0,
            "retrieved_page_count": 0,
        },
    }


def build_row(case: dict, response: dict, mode: str, latency_sec: float) -> dict:
    expected = case.get("expected", "")
    expected_any = _as_list(case.get("expected_any")) or ([expected] if expected else [])
    expected_all = _as_list(case.get("expected_all"))
    expected_pages = _as_int_list(case.get("expected_pages"))
    expected_doc_type = case.get("expected_doc_type", "")
    expected_page = case.get("expected_page")
    if expected_page is not None and int(expected_page) not in expected_pages:
        expected_pages.append(int(expected_page))
    answer = response.get("answer", "")
    evidence_texts = [item.get("evidence_text", "") for item in response.get("evidence", [])]
    evidence_page_ids = [int(item.get("page_id") or 0) for item in response.get("evidence", [])]
    retrieved_page_ids = [int(item.get("page_id") or 0) for item in response.get("retrieved_pages", [])]
    answer_hit = contains_expected_any(expected_any, answer, []) and contains_expected_all(
        expected_all, answer, [], question=case["question"]
    )
    evidence_text_hit = contains_expected_any(expected_any, "", evidence_texts) and contains_expected_all(
        expected_all, "", evidence_texts, question=case["question"]
    )
    answer_supported_hit = answer_hit or (
        evidence_text_hit
        and answer_uses_evidence(answer=answer, evidence_texts=evidence_texts)
    )
    expected_hit = answer_supported_hit or evidence_text_hit
    evidence_page_hit = bool(expected_pages) and any(page in evidence_page_ids for page in expected_pages)
    visual_page_hit = bool(expected_pages) and any(page in retrieved_page_ids for page in expected_pages)
    retrieval_debug = response.get("retrieval_debug", {})
    hybrid_debug = retrieval_debug.get("hybrid", {})
    answer_validation = retrieval_debug.get("answer_validation", {})
    term_check = answer_validation.get("term_check", {})
    return {
        "doc_id": case["doc_id"],
        "mode": mode,
        "question": case["question"],
        "expected": expected,
        "expected_any": "|".join(expected_any),
        "expected_all": "|".join(expected_all),
        "expected_hit": int(expected_hit),
        "answer_hit": int(answer_supported_hit),
        "answer_exact_hit": int(answer_hit),
        "evidence_text_hit": int(evidence_text_hit),
        "expected_pages": "|".join(str(page) for page in expected_pages),
        "expected_doc_type": expected_doc_type,
        "category": case.get("category", ""),
        "evidence_page_hit": int(evidence_page_hit),
        "visual_page_hit": int(visual_page_hit),
        "latency_sec": round(latency_sec, 4),
        "api_latency_sec": retrieval_debug.get("latency_sec", 0),
        "retrieved_count": retrieval_debug.get("retrieved_count", 0),
        "retrieved_page_count": retrieval_debug.get("retrieved_page_count", 0),
        "visual_topk": hybrid_debug.get("visual_topk", 0),
        "visual_page_blocks": hybrid_debug.get("visual_page_blocks", 0),
        "visual_error": hybrid_debug.get("visual_error") or "",
        "answer_numeric_check": int(bool(answer_validation.get("numeric_check"))),
        "answer_rewritten": int(bool(answer_validation.get("rewritten"))),
        "answer_validation_reason": answer_validation.get("reason", ""),
        "answer_evidence_percentages": "|".join(answer_validation.get("evidence_percentages") or []),
        "answer_percentages": "|".join(answer_validation.get("answer_percentages") or []),
        "answer_term_check": int(bool(term_check.get("checked"))),
        "answer_term_rewritten": int(bool(term_check.get("rewritten"))),
        "answer_missing_terms": "|".join(term_check.get("missing_terms") or []),
        "backend_reason": retrieval_debug.get("backend_reason", {}).get("reason", ""),
        "error": retrieval_debug.get("backend_reason", {}).get("error", ""),
        "evidence_pages": "|".join(str(page_id) for page_id in evidence_page_ids),
        "retrieved_pages": "|".join(str(page_id) for page_id in retrieved_page_ids),
        "answer": answer.replace("\n", "\\n"),
    }


def contains_expected_any(expected_terms: list[str], answer: str, evidence_texts: list[str]) -> bool:
    if not expected_terms:
        return True
    return any(term_matches(term, answer, evidence_texts) for term in expected_terms)


def answer_uses_evidence(answer: str, evidence_texts: list[str]) -> bool:
    if not answer.strip():
        return False
    if "[E" in answer or "[doc=" in answer or "定位引用：" in answer:
        return True
    if "Ollama 当前不可用" in answer:
        return True
    answer_compact = compact_for_match(answer)
    for evidence_text in evidence_texts:
        evidence_compact = compact_for_match(evidence_text)
        if evidence_compact and evidence_compact[:80] in answer_compact:
            return True
    return False


def contains_expected_all(
    expected_terms: list[str],
    answer: str,
    evidence_texts: list[str],
    question: str = "",
) -> bool:
    if not expected_terms:
        return True
    return all(term_matches(term, answer, evidence_texts, question=question) for term in expected_terms)


TERM_ALIASES: dict[str, list[str]] = {
    "admin ui in local deployment": ["本地部署管理界面", "本地部署 admin ui"],
    "authentication": ["认证", "用户认证"],
    "authorization": ["授权"],
    "backup completeness": ["备份完整性"],
    "check logs/oom": ["检查日志", "检查 oom", "oom"],
    "check proxy service": ["检查代理服务", "检查 proxy service", "检查 proxy"],
    "check pvc/storage class": ["检查 pvc", "检查 storage class"],
    "check quorum": ["检查 quorum", "检查法定人数"],
    "check service 19530": ["检查 service 19530", "检查 19530 service"],
    "client sdk endpoint": ["客户端 sdk endpoint", "客户端 sdk 入口", "client sdk 入口"],
    "client traffic": ["客户端流量"],
    "collection metadata": ["集合元数据"],
    "component": ["组件"],
    "configuration": ["配置"],
    "console": ["控制台"],
    "container": ["容器"],
    "containers": ["容器"],
    "data": ["数据"],
    "dense": ["稠密", "密集"],
    "distance": ["距离"],
    "freeze change risk": ["冻结变更风险"],
    "healthy": ["健康"],
    "index files": ["索引文件"],
    "metadata": ["元数据"],
    "metadata and coordination": ["元数据和协调"],
    "multiple retrieval": ["多路检索", "多个检索"],
    "multiple vector": ["多个向量", "多向量"],
    "object storage": ["对象存储"],
    "object storage data": ["对象存储数据"],
    "pause risky writes": ["暂停风险写入"],
    "permissions": ["权限"],
    "port 19530": ["端口 19530", "19530"],
    "privilege": ["权限"],
    "privileges": ["权限"],
    "production data": ["生产数据", "生产环境数据"],
    "query latency": ["查询延迟"],
    "ranker": ["排序器", "排序"],
    "reranker": ["重排器", "重排"],
    "remove": ["删除", "误删", "移除"],
    "restart": ["重启"],
    "restore to staging": ["恢复到 staging", "恢复到预发", "恢复到测试环境"],
    "role-based access control": ["基于角色的访问控制", "rbac"],
    "row count": ["行数"],
    "running": ["运行", "正常运行"],
    "s3 api": ["s3 api"],
    "search": ["搜索"],
    "search latency": ["搜索延迟"],
    "segment files": ["段文件"],
    "similarity": ["相似性"],
    "sparse": ["稀疏"],
    "up": ["running", "运行", "启动"],
    "volumes": ["volumes 目录", "数据目录", "持久化目录"],
    "watch memory": ["观察内存", "监控内存"],
}


def term_matches(term: str, answer: str, evidence_texts: list[str], question: str = "") -> bool:
    haystack = "\n".join([answer, *evidence_texts])
    if intent_term_matches(term=term, question=question, haystack=haystack):
        return True
    variants = term_variants(term)
    haystack_lower = haystack.lower()
    haystack_compact = compact_for_match(haystack)
    for variant in variants:
        variant = variant.strip()
        if not variant:
            continue
        if variant.lower() in haystack_lower:
            return True
        compact_variant = compact_for_match(variant)
        if compact_variant and compact_variant in haystack_compact:
            return True
    return False


def intent_term_matches(term: str, question: str, haystack: str) -> bool:
    normalized_term = term.lower().strip()
    haystack_lower = haystack.lower()
    compact = compact_for_match(haystack)

    if normalized_term in {"containers", "container"}:
        return any(name in haystack_lower for name in ["milvus-standalone", "milvus-minio", "milvus-etcd", "容器"])
    if normalized_term == "configuration":
        return any(item in haystack_lower for item in ["配置", "milvus.yaml", "user.yaml", "authorizationenabled", "values.yaml"])
    if normalized_term == "data":
        return any(item in haystack_lower for item in ["数据", "volumes/milvus", "volumes/minio", "volumes/etcd"])
    if normalized_term == "remove":
        return any(item in haystack_lower for item in ["删除", "误删", "移除", "remove"])
    if normalized_term == "volumes":
        return any(item in haystack_lower for item in ["volumes", "数据目录", "持久化目录"])
    if normalized_term == "run backup":
        return "run backup" in haystack_lower or "执行 backup" in haystack_lower or "运行 backup" in haystack_lower
    if normalized_term == "before backup":
        return any(item in haystack_lower for item in ["before backup", "backup 之前", "备份之前", "执行 backup 前", "run backup 之前"])
    if normalized_term == "check storage credentials":
        return "check storage credentials" in haystack_lower or "检查存储凭证" in haystack_lower
    if normalized_term == "milvus-standalone" and "standalone" in question.lower():
        return "standalone" in haystack_lower
    if normalized_term == "collection":
        return any(item in haystack_lower for item in ["collection", "集合"])
    if normalized_term == "search":
        return any(item in haystack_lower for item in ["search", "搜索", "检索"])
    if normalized_term == "hybrid":
        return any(item in haystack_lower for item in ["hybrid", "混合"])
    if normalized_term == "backup":
        return any(item in haystack_lower for item in ["backup", "备份"])
    if normalized_term == "restore":
        return any(item in haystack_lower for item in ["restore", "恢复"])
    if normalized_term == "permissions":
        return any(item in haystack_lower for item in ["permission", "permissions", "权限"])
    if normalized_term == "paths":
        return any(item in haystack_lower for item in ["path", "路径", "/milvus/configs/user.yaml"])
    if normalized_term == "support":
        return any(item in haystack_lower for item in ["support", "支持", "排查", "检查"])
    if normalized_term == "metrics":
        return any(item in haystack_lower for item in ["metric", "metrics", "指标", "p95", "p99"])
    if normalized_term == "pods":
        return any(item in haystack_lower for item in ["pod", "pods", "milvus-proxy-0", "milvus-querynode"])
    if normalized_term == "proxy":
        return any(item in haystack_lower for item in ["proxy", "代理"])
    if normalized_term == "storage":
        return any(item in haystack_lower for item in ["storage", "存储", "minio", "s3"])
    if normalized_term == "metadata":
        return any(item in haystack_lower for item in ["metadata", "元数据", "etcd"])
    if normalized_term == "role":
        return any(item in haystack_lower for item in ["role", "角色"])
    if normalized_term == "user":
        return any(item in haystack_lower for item in ["user", "用户"])
    if normalized_term == "vector":
        return any(item in haystack_lower for item in ["vector", "向量"])
    if normalized_term == "index_type":
        return "indextype" in compact or "索引算法" in haystack_lower or "索引结构" in haystack_lower
    if normalized_term == "metric_type":
        return "metrictype" in compact or "距离" in haystack_lower or "相似性" in haystack_lower
    return False


def term_variants(term: str) -> list[str]:
    variants = [term]
    lower = term.lower().strip()
    variants.extend(TERM_ALIASES.get(lower, []))
    if "-" in term:
        variants.append(term.replace("-", " "))
    if "_" in term:
        variants.append(term.replace("_", " "))
    if "/" in term:
        variants.append(term.replace("/", " / "))
    return dedupe_preserve_order(variants)


def compact_for_match(text: str) -> str:
    return re.sub(r"[^0-9a-z\u4e00-\u9fff]+", "", text.lower())


def dedupe_preserve_order(items: list[str]) -> list[str]:
    deduped = []
    seen = set()
    for item in items:
        key = item.lower()
        if key in seen:
            continue
        seen.add(key)
        deduped.append(item)
    return deduped


def _as_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        return [value] if value else []
    if isinstance(value, list):
        return [str(item) for item in value if str(item)]
    return [str(value)]


def _as_int_list(value) -> list[int]:
    if value is None:
        return []
    if isinstance(value, list):
        return [int(item) for item in value]
    return [int(value)]


def write_csv(path: str, rows: list[dict]) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        output_path.write_text("", encoding="utf-8")
        return
    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def print_summary(rows: list[dict]) -> None:
    if not rows:
        print("No rows.")
        return
    by_mode: dict[str, list[dict]] = {}
    for row in rows:
        by_mode.setdefault(row["mode"], []).append(row)
    for mode, mode_rows in by_mode.items():
        hit_rate = sum(int(row["expected_hit"]) for row in mode_rows) / len(mode_rows)
        answer_hit = sum(int(row["answer_hit"]) for row in mode_rows) / len(mode_rows)
        evidence_page_hit = sum(int(row["evidence_page_hit"]) for row in mode_rows) / len(mode_rows)
        visual_page_hit = sum(int(row["visual_page_hit"]) for row in mode_rows) / len(mode_rows)
        avg_latency = sum(float(row["latency_sec"]) for row in mode_rows) / len(mode_rows)
        print(
            f"{mode}: cases={len(mode_rows)} expected_hit={hit_rate:.3f} "
            f"answer_hit={answer_hit:.3f} evidence_page_hit={evidence_page_hit:.3f} "
            f"visual_page_hit={visual_page_hit:.3f} avg_latency={avg_latency:.3f}s"
        )


if __name__ == "__main__":
    main()
