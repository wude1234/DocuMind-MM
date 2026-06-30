# Milvus Vector Index Fields

        Source: https://milvus.io/docs/index-vector-fields.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: index
- document_type: index
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes vector index configuration concepts for support questions. It is a curated POC document based on the official vector index documentation.

## Index parameters

When creating an index on a vector field, applications specify an index_type and metric_type. The index_type describes the indexing algorithm or structure. The metric_type describes how vector distance or similarity is calculated.

## Support checks

If search quality or performance is poor, verify that the index exists, the index_type is suitable for the vector field, the metric_type matches how embeddings were produced, and the collection has been loaded after index creation.
