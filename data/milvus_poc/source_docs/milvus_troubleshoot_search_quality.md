# Milvus Search Quality Troubleshooting

        Source: https://milvus.io/docs/single-vector-search.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: search_quality
- document_type: troubleshooting
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support playbook addresses cases where search works but results are poor, unstable, or not aligned with user expectations.

## Embedding checks

First verify that the query vector and indexed vectors are produced by the same embedding model, preprocessing pipeline, vector dimension, normalization strategy, and language handling rules.

## Index checks

Check index_type, metric_type, index build status, and whether the collection was loaded after index creation. A wrong metric_type can make relevant vectors rank poorly even when the application code is correct.

## Data checks

Check whether the expected entity was inserted, whether metadata filters exclude it, whether it belongs to the selected database, collection, or partition, and whether deleted or stale records are being compared.

## Evaluation method

For a RAG system, evaluate search quality with labeled questions, expected document ids, expected pages, answer terms, and failure categories rather than relying on a single demo query.

## Common conclusion

Poor search quality is often a pipeline issue involving embeddings, metadata, filters, or metrics. It should not be blamed on Milvus storage until those layers are checked.
