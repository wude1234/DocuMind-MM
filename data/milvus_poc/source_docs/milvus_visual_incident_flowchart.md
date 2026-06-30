# Milvus Incident Triage Flowchart

        Source: https://milvus.io/docs/troubleshooting.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: troubleshooting
- document_type: visual
- product_version: latest
- source: curated_visual_poc
- permission_group: tech_support
- effective_status: active

        ## Purpose

This visual runbook provides a decision flow for Milvus incident triage. It is designed to test whether the RAG system can retrieve and cite a visual flowchart page.

## Flowchart reading guide

The flow starts with a user report, then checks service reachability, pod or container health, etcd health, object storage health, collection load state, and finally search quality. If service is unreachable, the next visual step is to check proxy service and port 19530.

## Visual question targets

The flowchart page is designed to answer questions about the next step after an unreachable endpoint, after etcd is unhealthy, after object storage errors, and after loaded collections still produce poor results.
