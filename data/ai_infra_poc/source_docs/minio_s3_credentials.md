# MinIO S3 Access Key and Secret Key

Source: https://docs.min.io/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: MinIO
- component: credentials
- document_type: security
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `S3 credential troubleshooting` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- AccessDenied
- SignatureDoesNotMatch

## Triage Checklist

- access key
- secret key
- policy
- endpoint

## Commands and Evidence

- `mc alias set`
- `mc admin user info`
- `mc admin policy info`

## Metrics and Signals

- policy name
- credential scope

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `MinIO`, `credentials`, `security`, `access key`, and `mc alias set`.
