# Prometheus Recording Rules and Dashboards

Source: https://prometheus.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Prometheus
- component: rules
- document_type: observability
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `recording rule support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- dashboard slow
- rule evaluation failed

## Triage Checklist

- rule group
- evaluation interval
- recorded series

## Commands and Evidence

- `curl /rules`
- `promtool check rules`
- `query recorded metric`

## Metrics and Signals

- evaluation duration
- series cardinality

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Prometheus`, `rules`, `observability`, `rule group`, and `curl /rules`.
