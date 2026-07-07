# Kubernetes Service Networking and Endpoint Checks

Source: https://kubernetes.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Kubernetes
- component: service
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `Service discovery and traffic routing` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- service has no endpoints
- connection refused

## Triage Checklist

- selector labels
- endpoint slices
- targetPort

## Commands and Evidence

- `kubectl get svc`
- `kubectl get endpointslice`
- `kubectl describe svc`

## Metrics and Signals

- endpoint count
- service port

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Kubernetes`, `service`, `networking`, `selector labels`, and `kubectl get svc`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `ports_table`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- endpoint count
- service port
