from __future__ import annotations

import json
from pathlib import Path

from scripts.build_milvus_eval_cases import build_cases


def test_milvus_eval_cases_have_required_fields() -> None:
    path = Path("eval_cases.milvus.jsonl")
    rows = [
        json.loads(line)
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    assert len(rows) == 500
    categories = {row.get("category") for row in rows}
    assert {
        "deployment",
        "configuration",
        "security",
        "search",
        "troubleshooting",
        "administration",
        "index",
        "backup",
        "filtering",
        "performance",
        "visual",
    }.issubset(categories)

    for row in rows:
        assert row.get("doc_id")
        assert row.get("question")
        assert row.get("category")
        assert row.get("expected_any") or row.get("expected_all")
        assert row.get("expected_doc_type")
        assert row.get("expected_pages")


def test_build_milvus_eval_cases_generates_full_seed_set() -> None:
    rows = build_cases()

    assert len(rows) == 500
    assert rows[0]["case_id"] == "milvus_001"
    assert rows[0]["product"] == "Milvus"
    assert rows[0]["permission_group"] == "tech_support"
    assert {row["expected_doc_type"] for row in rows} >= {
        "deployment",
        "configuration",
        "security",
        "search",
        "troubleshooting",
        "administration",
        "index",
        "backup",
        "filtering",
        "performance",
        "visual",
    }
    assert {row["doc_id"] for row in rows} >= {
        "milvus_install_cluster_helm",
        "milvus_backup_restore",
        "milvus_scalar_filtering",
        "milvus_troubleshoot_latency",
        "milvus_visual_cluster_architecture",
        "milvus_visual_monitoring_dashboard",
        "milvus_visual_k8s_pod_status",
        "milvus_visual_ports_components_table",
        "milvus_visual_incident_flowchart",
        "milvus_visual_backup_restore_flow",
    }
    visual_rows = [row for row in rows if row["category"] == "visual"]
    text_rows = [row for row in rows if row["category"] != "visual"]
    assert len(text_rows) == 333
    assert len(visual_rows) == 167
    assert all(row["expected_pages"] == [2] for row in visual_rows)
