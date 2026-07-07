# MinIO Bucket Policy and Permissions

Source: https://docs.min.io/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: MinIO
- component: bucket
- document_type: security
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `bucket-level permission support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- cannot read object
- write denied

## Triage Checklist

- bucket policy
- prefix rule
- anonymous access

## Commands and Evidence

- `mc anonymous get`
- `mc policy`
- `mc stat`

## Metrics and Signals

- allowed action
- bucket name

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `MinIO`, `bucket`, `security`, `bucket policy`, and `mc anonymous get`.
