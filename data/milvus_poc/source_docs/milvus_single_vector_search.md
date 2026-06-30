# Milvus Basic Vector Search

        Source: https://milvus.io/docs/single-vector-search.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: vector_search
- document_type: search
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes basic vector search concepts for support questions. It is based on the official single-vector search documentation and rewritten for POC use.

## Core inputs

A basic vector search targets a collection and a vector field. Common inputs include the query vector, anns_field or vector field name, limit, output fields, and optional filter expressions. The limit parameter controls how many top search results are returned.

## Support checks

If search returns unexpected results, verify that the collection exists, data has been inserted, the collection is loaded, the vector dimension matches the field schema, and the metric_type is compatible with the index and query vectors.
