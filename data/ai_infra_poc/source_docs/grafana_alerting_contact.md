# Grafana Grafana Alerting Contact Points

Source: https://grafana.com/docs/grafana/latest/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Grafana
- component: alerting
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `alert delivery support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- notification not sent
- duplicate alert

## Triage Checklist

- contact point
- notification policy
- silence

## Commands and Evidence

- `alert rule test`
- `notification history`
- `server logs`

## Metrics and Signals

- delivery status
- alert state

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Grafana`, `alerting`, `observability`, `contact point`, and `alert rule test`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `dashboard`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- delivery status
- alert state
