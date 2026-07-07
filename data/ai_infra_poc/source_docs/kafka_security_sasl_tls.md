# Apache Kafka SASL TLS Authentication

Source: https://kafka.apache.org/documentation/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Apache Kafka
- component: auth
- document_type: security
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `Kafka auth support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- authentication failed
- SSL handshake failed

## Triage Checklist

- SASL mechanism
- truststore
- principal

## Commands and Evidence

- `openssl s_client`
- `kcat`
- `broker logs`

## Metrics and Signals

- auth error
- certificate expiry

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Apache Kafka`, `auth`, `security`, `SASL mechanism`, and `openssl s_client`.
