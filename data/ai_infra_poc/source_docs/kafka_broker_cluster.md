# Apache Kafka Broker Cluster and Controller

Source: https://kafka.apache.org/documentation/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Apache Kafka
- component: broker
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `Kafka broker support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- broker unavailable
- controller election

## Triage Checklist

- broker id
- controller
- cluster id

## Commands and Evidence

- `kafka-broker-api-versions`
- `kafka-metadata-quorum`
- `broker logs`

## Metrics and Signals

- active controller
- broker count

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Apache Kafka`, `broker`, `operations`, `broker id`, and `kafka-broker-api-versions`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `architecture`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- active controller
- broker count
