# Milvus Latency Troubleshooting

        Source: https://milvus.io/docs/performance_faq.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: performance
- document_type: performance
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This playbook summarizes latency troubleshooting for Milvus support tickets. It focuses on finding the bottleneck before changing index or cluster settings.

## Latency breakdown

Break latency into client time, network time, proxy time, query scheduling, query node execution, segment loading, scalar filtering, reranking in the application, and downstream LLM generation if the workload is RAG.

## Common causes

Common causes include cold collection load, insufficient query node memory, too many small segments, expensive scalar filters, high concurrent search load, object storage pressure, CPU throttling, and cross-zone network latency.

## Evidence

Collect p50, p95, and p99 latency, request rate, result limit, vector dimension, index type, metric type, filter expression, collection size, loaded replica count, and resource group assignment.

## Isolation

Compare a query without scalar filters, a query with lower top-k, a warm collection after load, and a single-tenant resource group to isolate whether the bottleneck is retrieval, filtering, loading, or resource contention.

## RAG warning

In RAG systems, Milvus retrieval latency and LLM answer latency should be measured separately. A slow generated answer does not necessarily mean vector search is slow.
