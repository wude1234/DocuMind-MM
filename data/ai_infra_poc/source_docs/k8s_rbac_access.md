# Kubernetes RBAC Authorization Checks

Source: https://kubernetes.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Kubernetes
- component: rbac
- document_type: security
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `Service account and permission troubleshooting` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- forbidden error
- cannot list resource

## Triage Checklist

- RoleBinding
- ClusterRole
- service account

## Commands and Evidence

- `kubectl auth can-i`
- `kubectl get rolebinding`
- `kubectl describe clusterrole`

## Metrics and Signals

- allowed verb
- namespace

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Kubernetes`, `rbac`, `security`, `RoleBinding`, and `kubectl auth can-i`.
