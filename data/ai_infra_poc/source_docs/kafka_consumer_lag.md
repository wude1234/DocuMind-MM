# Apache Kafka Consumer Lag Troubleshooting

Source: https://kafka.apache.org/documentation/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Apache Kafka
- component: consumer
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `consumer group support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- consumer lag high
- rebalance loop

## Triage Checklist

- consumer group
- offset
- partition assignment

## Commands and Evidence

- `kafka-consumer-groups --describe`
- `consumer logs`
- `broker metrics`

## Metrics and Signals

- lag
- current offset

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Apache Kafka`, `consumer`, `performance`, `consumer group`, and `kafka-consumer-groups --describe`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `dashboard`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- lag
- current offset
