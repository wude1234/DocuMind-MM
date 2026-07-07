# Apache Pulsar Pulsar Auth and TLS

Source: https://pulsar.apache.org/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Apache Pulsar
- component: auth
- document_type: security
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `authentication support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- auth failed
- TLS error

## Triage Checklist

- token
- TLS cert
- role permissions

## Commands and Evidence

- `pulsar-client consume`
- `broker logs`
- `admin roles`

## Metrics and Signals

- auth result
- certificate status

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Apache Pulsar`, `auth`, `security`, `token`, and `pulsar-client consume`.
