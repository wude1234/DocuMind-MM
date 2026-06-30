from __future__ import annotations

import json

from scripts.build_milvus_poc_docs import build_dataset


def test_build_milvus_poc_docs_creates_manifest_and_pdfs(tmp_path) -> None:
    summary = build_dataset(tmp_path / "milvus_poc")
    manifest_path = tmp_path / "milvus_poc" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert summary["doc_count"] >= 36
    assert manifest_path.exists()
    assert len(manifest) == summary["doc_count"]
    first = manifest[0]
    assert first["doc_id"]
    assert first["metadata"]["product"] == "Milvus"
    assert first["metadata"]["permission_group"] == "tech_support"
    assert (tmp_path / "milvus_poc" / "pdfs" / f"{first['doc_id']}.pdf").exists()
    assert (tmp_path / "milvus_poc" / "source_docs" / f"{first['doc_id']}.md").exists()
    assert {
        item["doc_id"]
        for item in manifest
    } >= {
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
    visual_docs = [
        item for item in manifest
        if item["metadata"].get("document_type") == "visual"
    ]
    assert len(visual_docs) >= 6
