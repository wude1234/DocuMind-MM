# Grafana Dashboard Variables and Templating

Source: https://grafana.com/docs/grafana/latest/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Grafana
- component: dashboard
- document_type: observability
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `dashboard variable support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- empty dashboard panel
- wrong namespace

## Triage Checklist

- variable query
- label values
- refresh mode

## Commands and Evidence

- `inspect query`
- `query label_values`
- `dashboard JSON`

## Metrics and Signals

- variable value
- panel query

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Grafana`, `dashboard`, `observability`, `variable query`, and `inspect query`.
