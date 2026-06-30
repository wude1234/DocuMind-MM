# Milvus Compaction and Storage Reclaim

        Source: https://milvus.io/docs/compact-data.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: maintenance
- document_type: maintenance
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note explains compaction in Milvus. It is often needed when customers expect delete operations to immediately reduce storage usage.

## Compaction role

Compaction reorganizes or merges segment data and can help reclaim storage after deletes or reduce the number of small segments. It is part of background maintenance rather than a client-side delete confirmation.

## Delete relationship

Delete marks entities as removed logically. Physical storage may remain until compaction and garbage collection style maintenance complete. This is why disk usage may not fall immediately after a delete.

## Support checks

When storage does not shrink, check delete volume, compaction configuration, compaction progress, segment count, object storage lifecycle policy, and whether enough time has passed for background tasks.

## Search impact

Too many small segments can affect search overhead, loading behavior, and compaction pressure. Support engineers should correlate segment count with ingestion patterns and query latency.

## Evidence

Useful evidence includes segment statistics, compaction logs, object storage usage over time, delete request timestamps, and collection or partition names involved.
