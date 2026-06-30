# Milvus Scalar Filtering Rules

        Source: https://milvus.io/docs/filtered-search.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: filtering
- document_type: filtering
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes scalar filtering in Milvus search and query operations. It is important for RAG systems that need permission, tenant, language, or version filters.

## Filter expression

Milvus supports filter expressions over scalar fields. Applications commonly filter by id, tenant_id, category, timestamp, language, status, or other metadata fields before or during vector search.

## Operators

Filter expressions may use comparison operators, boolean logic, in-list checks, string matching, JSON field access, or array related conditions depending on field type and version.

## Support checks

When filtering returns zero results, verify the field name, field type, quoted string values, case sensitivity, expression syntax, whether data was inserted with the expected metadata, and whether the target collection is loaded.

## RAG relevance

In enterprise RAG, scalar filters are often mandatory. A support assistant should not return private tenant documents, deprecated product versions, or documents outside the user's permission group.

## Debug evidence

Collect the exact filter expression, target collection schema, sample inserted rows, SDK request payload, and a query without the filter to separate retrieval problems from filter problems.
