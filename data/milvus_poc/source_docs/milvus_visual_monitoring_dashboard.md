# Milvus Monitoring Dashboard Visual Runbook

        Source: https://milvus.io/docs/monitor.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: observability
- document_type: visual
- product_version: latest
- source: curated_visual_poc
- permission_group: tech_support
- effective_status: active

        ## Purpose

This visual runbook simulates a compact monitoring dashboard for Milvus incident triage. It is not a real Grafana export, but it mirrors the evidence a support engineer expects in a ticket.

## Dashboard reading guide

The dashboard highlights p99 latency, error rate, query node memory, object storage errors, compaction backlog, and sealed segment count. Red status means immediate investigation, amber status means watch or correlate with workload changes, and green status means normal.

## Visual question targets

The dashboard page is designed to answer questions about abnormal p99 latency, object storage errors, compaction backlog, high query node memory, and which panel is marked red.
