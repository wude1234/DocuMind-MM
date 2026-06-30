# Milvus Helm Values Configuration

        Source: https://milvus.io/docs/configure-helm.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: cluster
- document_type: configuration
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note describes how support engineers reason about Milvus configuration in Helm deployments. It is a curated POC document based on the official Helm configuration guidance.

## values.yaml role

In a Helm deployment, values.yaml is the main configuration entry. It can control image tags, component replicas, resources, node selectors, affinity, tolerations, service settings, persistence, external object storage, etcd, and message queue options.

## Upgrade behavior

After changing values.yaml, the normal action is helm upgrade rather than editing running pods directly. Direct pod edits are temporary and may be lost after a restart, rollout, or chart upgrade.

## Common mistakes

Frequent configuration mistakes include wrong indentation, stale chart values, using a wrong namespace, applying a setting to the wrong component, and forgetting to verify the effective rendered manifest with helm template or helm get values.

## Resource requests

When tuning CPU and memory, check both requests and limits. Too small requests can lead to scheduling contention, while too strict limits can cause OOMKilled containers or throttled query performance under load.

## Support evidence

Useful evidence includes the values.yaml diff, helm release name, chart version, image tag, kubectl describe pod output, recent events, and logs from the affected Milvus component.
