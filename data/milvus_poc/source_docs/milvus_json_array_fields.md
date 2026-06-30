# Milvus JSON and Array Fields

        Source: https://milvus.io/docs/use-json-fields.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: schema
- document_type: schema
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note explains JSON and array fields for metadata-rich Milvus applications. It is useful when customers store tags, attributes, ACL lists, or nested metadata.

## JSON fields

JSON fields store structured attributes that may not fit a fixed scalar column. They are convenient for flexible metadata, but support engineers must check whether the filter expression uses the correct JSON path and compatible value type.

## Array fields

Array fields can store multiple values such as tags, labels, or category ids. Array filtering requires operators or expressions that match the field type and expected containment behavior.

## RAG examples

A RAG system may use JSON metadata for document attributes and array fields for permission groups, product tags, language variants, or supported versions.

## Debug checks

If JSON or array filtering returns no results, verify inserted sample values, field declaration, expression syntax, quote style, array element type, and whether the SDK serializes the payload as expected.

## Design warning

Use explicit scalar fields for high-frequency filters when possible. Highly dynamic JSON can make performance tuning, validation, and explainability harder in enterprise search systems.
