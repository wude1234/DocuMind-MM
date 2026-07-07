# etcd Snapshot Backup and Restore

Source: https://etcd.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: etcd
- component: snapshot
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `disaster recovery runbook` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- data restore needed
- snapshot missing

## Triage Checklist

- snapshot save
- revision
- restore data-dir

## Commands and Evidence

- `etcdctl snapshot save`
- `etcdctl snapshot status`
- `etcdutl snapshot restore`

## Metrics and Signals

- snapshot revision
- db size

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `etcd`, `snapshot`, `backup`, `snapshot save`, and `etcdctl snapshot save`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `flowchart`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- snapshot revision
- db size
