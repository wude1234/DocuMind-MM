# vLLM vLLM on Kubernetes and Helm

Source: https://docs.vllm.ai/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: vLLM
- component: kubernetes
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `Kubernetes deployment support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- pod OOM
- GPU not visible

## Triage Checklist

- resources.limits
- node selector
- runtime class

## Commands and Evidence

- `kubectl describe pod`
- `helm get values`
- `nvidia-smi`

## Metrics and Signals

- GPU allocatable
- pod phase

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `vLLM`, `kubernetes`, `deployment`, `resources.limits`, and `kubectl describe pod`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `pod_status`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- GPU allocatable
- pod phase
