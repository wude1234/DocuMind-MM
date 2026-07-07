# Prometheus TSDB Storage and Retention

Source: https://prometheus.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Prometheus
- component: tsdb
- document_type: storage
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `storage retention support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- disk full
- retention too short

## Triage Checklist

- retention time
- block size
- WAL

## Commands and Evidence

- `promtool tsdb analyze`
- `du -sh`
- `curl /status/tsdb`

## Metrics and Signals

- head series
- block count

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Prometheus`, `tsdb`, `storage`, `retention time`, and `promtool tsdb analyze`.
