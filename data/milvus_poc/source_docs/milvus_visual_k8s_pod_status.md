# Milvus Kubernetes Pod Status Visual Runbook

        Source: https://milvus.io/docs/install_cluster-helm.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: cluster
- document_type: visual
- product_version: latest
- source: curated_visual_poc
- permission_group: tech_support
- effective_status: active

        ## Purpose

This visual runbook simulates kubectl get pods output for a Milvus cluster support ticket. The table page contains status, restart count, age, and support action columns.

## Table reading guide

Most Milvus pods are Running, but the querynode-1 row is CrashLoopBackOff with restart count 7. The minio-0 row is Pending and should be checked for PVC and storage class problems.

## Visual question targets

The status table is designed to answer visual questions about which pod is CrashLoopBackOff, which pod is Pending, which component has the most restarts, and which action a support engineer should take.
