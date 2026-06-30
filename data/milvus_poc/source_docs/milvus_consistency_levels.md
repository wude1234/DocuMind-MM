# Milvus Consistency Levels

        Source: https://milvus.io/docs/consistency.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: consistency
- document_type: consistency
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note helps support engineers answer questions about read visibility after insert, upsert, delete, or flush operations in Milvus.

## Consistency idea

Consistency level controls how strict read visibility should be. A stronger level may wait for more recent writes to become visible, while a weaker level may favor lower latency or higher throughput.

## Common levels

Milvus deployments may expose consistency choices such as Strong, Bounded, Session, or Eventually depending on SDK and version. The application should choose a level that matches its freshness and latency requirement.

## Support symptom

A common symptom is that inserted data is not immediately visible in search results. This can involve consistency level, flush timing, load state, query node progress, or filter conditions.

## Triage

Ask whether the problem happens only immediately after writes, whether the same primary key can be queried later, whether flush was called, whether the collection is loaded, and what consistency level the client uses.

## Tradeoff

For support explanations, frame consistency as a freshness and latency tradeoff rather than as an indexing bug unless evidence points to index or ingestion failure.
