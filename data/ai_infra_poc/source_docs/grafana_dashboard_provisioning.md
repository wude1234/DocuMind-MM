# Grafana Dashboard Provisioning

Source: https://grafana.com/docs/grafana/latest/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Grafana
- component: provisioning
- document_type: deployment
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `dashboard provisioning support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- dashboard not loaded
- folder mismatch

## Triage Checklist

- provisioning path
- provider name
- folder

## Commands and Evidence

- `check provisioning YAML`
- `restart grafana`
- `server logs`

## Metrics and Signals

- provider status
- dashboard UID

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Grafana`, `provisioning`, `deployment`, `provisioning path`, and `check provisioning YAML`.
