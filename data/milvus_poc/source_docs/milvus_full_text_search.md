# Milvus Full Text Search

        Source: https://milvus.io/docs/full-text-search.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: search
- document_type: search
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes full text search concepts for Milvus support scenarios. It helps explain why lexical search can complement dense vector search in RAG.

## Lexical signal

Full text search uses tokenization and lexical matching over text fields. It is valuable when exact product names, error codes, command names, or configuration keys must be matched precisely.

## Hybrid retrieval

A RAG application may combine dense vector search, sparse lexical search, full text search, and reranking. Dense retrieval handles semantic similarity, while lexical retrieval protects exact terminology.

## Support checks

When full text search misses a term, check analyzer configuration, tokenization behavior, language, case normalization, indexed field, inserted text, and whether the query term is filtered out.

## Examples

Queries containing common.security.authorizationEnabled, docker compose up -d, OOMKilled, or metric_type are good examples where lexical signals can help retrieval quality.

## RAG evaluation

For enterprise RAG evaluation, include questions with exact configuration keys and error messages so a pure semantic retriever cannot look better than it really is.
