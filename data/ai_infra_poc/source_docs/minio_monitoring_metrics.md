# MinIO MinIO Metrics and Alerts

Source: https://docs.min.io/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: MinIO
- component: metrics
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `object storage observability` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- high S3 errors
- disk usage alert

## Triage Checklist

- Prometheus endpoint
- bucket metrics
- drive metrics

## Commands and Evidence

- `mc admin prometheus generate`
- `curl /minio/v2/metrics`
- `mc admin info`

## Metrics and Signals

- S3 error rate
- disk usage

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `MinIO`, `metrics`, `observability`, `Prometheus endpoint`, and `mc admin prometheus generate`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `dashboard`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- S3 error rate
- disk usage
