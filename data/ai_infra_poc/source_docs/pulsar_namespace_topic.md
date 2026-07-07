# Apache Pulsar Namespace and Topic Policies

Source: https://pulsar.apache.org/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Apache Pulsar
- component: namespace
- document_type: operations
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `topic policy support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- policy not applied
- topic backlog

## Triage Checklist

- namespace policy
- retention
- subscription

## Commands and Evidence

- `pulsar-admin namespaces policies`
- `pulsar-admin topics stats`
- `broker logs`

## Metrics and Signals

- backlog size
- retention policy

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Apache Pulsar`, `namespace`, `operations`, `namespace policy`, and `pulsar-admin namespaces policies`.
