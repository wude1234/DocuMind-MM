# Milvus Hybrid Search

        Source: https://milvus.io/docs/hybrid_search_with_milvus.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: hybrid_search
- document_type: search
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes hybrid search support questions. It is a curated version of the official Milvus hybrid search guide for the DocuMind-MM POC dataset.

## Why hybrid search

Hybrid search is used when a query needs more than one retrieval signal, such as dense vector similarity plus sparse or lexical matching, or multiple vector fields in the same collection. It is useful when semantic similarity alone does not capture all relevance signals.

## Reranking

Hybrid search may combine results from multiple retrieval paths. A ranker or reranker is used to merge and order candidates from these paths. Support engineers should check whether the application selected the correct vector fields, metric types, and ranker parameters.

## Difference from basic search

Basic vector search usually searches one vector field with one query vector. Hybrid search handles multiple retrieval requests and fuses their scores or reranks the candidates to produce a final result list.
