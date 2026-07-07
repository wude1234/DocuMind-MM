# Grafana Grafana Auth and Folder Permissions

Source: https://grafana.com/docs/grafana/latest/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Grafana
- component: rbac
- document_type: security
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `dashboard access support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- user cannot view dashboard
- permission denied

## Triage Checklist

- team role
- folder permission
- org role

## Commands and Evidence

- `check user role`
- `folder settings`
- `audit log`

## Metrics and Signals

- permission level
- org id

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Grafana`, `rbac`, `security`, `team role`, and `check user role`.
