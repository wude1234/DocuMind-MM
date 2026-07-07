# Kubernetes HPA Scaling and Metrics

Source: https://kubernetes.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Kubernetes
- component: autoscaling
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `Horizontal Pod Autoscaler support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- HPA not scaling
- unknown metrics

## Triage Checklist

- metrics-server
- target utilization
- current replicas

## Commands and Evidence

- `kubectl get hpa`
- `kubectl top pods`
- `kubectl describe hpa`

## Metrics and Signals

- CPU utilization
- replica count

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Kubernetes`, `autoscaling`, `scaling`, `metrics-server`, and `kubectl get hpa`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `dashboard`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- CPU utilization
- replica count
