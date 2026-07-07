# vLLM GPU Memory and OOM

Source: https://docs.vllm.ai/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: vLLM
- component: gpu
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `GPU memory troubleshooting` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- CUDA out of memory
- worker died

## Triage Checklist

- gpu memory utilization
- max model len
- tensor parallel

## Commands and Evidence

- `nvidia-smi`
- `vllm logs`
- `CUDA_VISIBLE_DEVICES`

## Metrics and Signals

- VRAM used
- KV cache

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `vLLM`, `gpu`, `performance`, `gpu memory utilization`, and `nvidia-smi`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `dashboard`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- VRAM used
- KV cache
