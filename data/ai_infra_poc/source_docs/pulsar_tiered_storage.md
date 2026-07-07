# Apache Pulsar Tiered Storage and Offload

Source: https://pulsar.apache.org/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Apache Pulsar
- component: tiered_storage
- document_type: storage
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `offload support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- offload failed
- object storage denied

## Triage Checklist

- bucket
- credentials
- offload policy

## Commands and Evidence

- `pulsar-admin topics offload`
- `broker logs`
- `object store logs`

## Metrics and Signals

- offload status
- object count

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Apache Pulsar`, `tiered_storage`, `storage`, `bucket`, and `pulsar-admin topics offload`.
