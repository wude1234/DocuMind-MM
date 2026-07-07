# NVIDIA GPU Operator DCGM Exporter Metrics

Source: https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: NVIDIA GPU Operator
- component: dcgm
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `GPU metrics support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- no GPU metrics
- exporter target down

## Triage Checklist

- dcgm-exporter
- Prometheus scrape
- GPU UUID

## Commands and Evidence

- `kubectl logs dcgm-exporter`
- `curl /metrics`
- `prometheus targets`

## Metrics and Signals

- GPU utilization
- memory used

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `NVIDIA GPU Operator`, `dcgm`, `observability`, `dcgm-exporter`, and `kubectl logs dcgm-exporter`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `dashboard`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- GPU utilization
- memory used
