# Milvus Cluster Upgrade with Helm

        Source: https://milvus.io/docs/upgrade_milvus_cluster-helm.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: cluster
- document_type: upgrade
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes upgrade planning for Milvus clusters deployed with Helm. It is designed for support tickets where a customer asks how to upgrade without losing data or service visibility.

## Pre-upgrade checklist

Before an upgrade, record the current Milvus version, Helm chart version, values.yaml, storage endpoints, message queue settings, and custom configuration. Confirm that backups and rollback notes are available before changing production clusters.

## Compatibility checks

Check version compatibility across Milvus, the Helm chart, etcd, object storage, message queue, SDK clients, and any backup tools. A support engineer should avoid mixing unverified chart values from different major versions.

## Upgrade action

The operational action is normally helm upgrade with the target chart version and a reviewed values.yaml. During the rollout, watch pod restarts, readiness probes, service endpoints, and errors from proxy, coordinators, query nodes, and data nodes.

## Post-upgrade validation

After the upgrade, run health checks, confirm collection metadata, load a representative collection, run search and query smoke tests, check logs, and compare latency or error rate with the pre-upgrade baseline.

## Rollback notes

Rollback is safer when the exact previous chart, values.yaml, image tags, and backup state are known. If metadata or storage schema migration happened, do not assume a rollback is safe without checking version-specific notes.
