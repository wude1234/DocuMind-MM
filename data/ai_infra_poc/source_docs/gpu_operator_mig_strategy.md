# NVIDIA GPU Operator MIG Strategy and Partitioning

Source: https://docs.nvidia.com/datacenter/cloud-native/gpu-operator/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: NVIDIA GPU Operator
- component: mig
- document_type: operations
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `MIG support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- MIG profile missing
- wrong GPU slice

## Triage Checklist

- MIG strategy
- profile name
- node label

## Commands and Evidence

- `nvidia-smi mig`
- `kubectl get node labels`
- `gpu-feature-discovery`

## Metrics and Signals

- MIG profile
- GPU slice

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `NVIDIA GPU Operator`, `mig`, `operations`, `MIG strategy`, and `nvidia-smi mig`.
