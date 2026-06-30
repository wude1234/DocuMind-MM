# Milvus Monitoring and Alerting

        Source: https://milvus.io/docs/monitor.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: observability
- document_type: observability
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes monitoring evidence for Milvus incidents. It is intended for support workflows where logs alone are not enough to explain latency, load failure, or resource pressure.

## Metric categories

Useful metrics include request rate, error rate, request latency, search latency, query latency, insert throughput, flush latency, compaction progress, segment count, memory usage, CPU usage, disk usage, and object storage errors.

## Component view

Milvus incidents should be inspected by component. Proxy metrics reflect client traffic, query node metrics reflect search and query serving, data node metrics reflect ingestion and flush, and coordinator metrics reflect metadata scheduling decisions.

## Alert examples

Common alerts include high p95 or p99 latency, rising error rate, OOMKilled pods, failed load, too many sealed segments, failed compaction, object storage access errors, and etcd leader or quorum instability.

## Dashboard evidence

A good support ticket should include the time window, affected collection, deployment topology, dashboards, pod restarts, Kubernetes events, and logs aligned to the same time range.

## Triage rule

When an incident involves both high latency and high resource usage, first determine whether the bottleneck is query serving, ingestion, indexing, object storage, or cluster scheduling.
