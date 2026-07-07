# Prometheus PromQL Query Debugging

Source: https://prometheus.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Prometheus
- component: promql
- document_type: observability
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `PromQL support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- empty query result
- wrong aggregation

## Triage Checklist

- label matcher
- range vector
- aggregation

## Commands and Evidence

- `promtool query`
- `curl /api/v1/query`
- `curl /api/v1/series`

## Metrics and Signals

- series count
- query duration

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Prometheus`, `promql`, `observability`, `label matcher`, and `promtool query`.
