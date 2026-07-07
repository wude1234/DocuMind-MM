# MinIO Object Healing and Drive Failure

Source: https://docs.min.io/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: MinIO
- component: healing
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `drive and object healing runbook` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- healing backlog
- drive replaced

## Triage Checklist

- heal status
- drive path
- erasure parity

## Commands and Evidence

- `mc admin heal`
- `mc admin info`
- `mc admin logs`

## Metrics and Signals

- objects healed
- drive state

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `MinIO`, `healing`, `maintenance`, `heal status`, and `mc admin heal`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `dashboard`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- objects healed
- drive state
