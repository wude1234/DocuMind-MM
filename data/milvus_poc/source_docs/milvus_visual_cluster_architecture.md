# Milvus Cluster Architecture Visual Runbook

        Source: https://milvus.io/docs/architecture_overview.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: architecture
- document_type: visual
- product_version: latest
- source: curated_visual_poc
- permission_group: tech_support
- effective_status: active

        ## Purpose

This visual runbook provides a page-level architecture diagram for Milvus cluster support questions. The diagram page is intentionally structured for visual retrieval evaluation.

## Diagram reading guide

Client traffic enters through Milvus Proxy on port 19530. Proxy coordinates with RootCoord, QueryCoord, DataCoord, and IndexCoord. QueryNode serves search, DataNode handles ingestion and flush, IndexNode builds vector indexes, etcd stores metadata, MinIO or S3 stores objects, and Pulsar or Kafka carries message streams.

## Visual question targets

The architecture page is designed to answer visual questions about request flow, proxy, coordinators, query nodes, data nodes, index nodes, etcd, object storage, and message queue dependencies.
