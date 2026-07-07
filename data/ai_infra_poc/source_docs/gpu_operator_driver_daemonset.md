# NVIDIA GPU Operator Driver DaemonSet Readiness

Source: https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: NVIDIA GPU Operator
- component: driver
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `GPU driver deployment support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- driver pod not ready
- kernel module missing

## Triage Checklist

- driver DaemonSet
- node kernel
- container toolkit

## Commands and Evidence

- `kubectl get pods -n gpu-operator`
- `kubectl logs driver`
- `nvidia-smi`

## Metrics and Signals

- driver version
- pod ready

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `NVIDIA GPU Operator`, `driver`, `deployment`, `driver DaemonSet`, and `kubectl get pods -n gpu-operator`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `pod_status`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- driver version
- pod ready
