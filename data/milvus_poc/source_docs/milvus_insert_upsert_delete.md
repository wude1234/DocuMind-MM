# Milvus Insert Upsert and Delete

        Source: https://milvus.io/docs/insert-update-delete.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: data_mutation
- document_type: mutation
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes data mutation behavior for Milvus applications. It helps diagnose questions about insert, upsert, delete, primary keys, and data visibility.

## Insert

Insert adds new entities to a collection. The input must match the collection schema, including vector dimension, scalar fields, primary key requirements, and dynamic field behavior if enabled.

## Upsert

Upsert is used when an application wants to insert new entities or replace entities with the same primary key. Support engineers should check whether the collection uses automatic or manual primary keys and whether the SDK version supports the expected behavior.

## Delete

Delete removes entities that match primary keys or filter expressions. Deleted entities may not immediately reduce physical storage until compaction or background maintenance reclaims space.

## Visibility

If a customer says newly inserted data cannot be searched, check flush behavior, consistency level, collection load state, index state, and whether the query filter excludes the new data.

## Common mistakes

Common mistakes include mismatched vector dimensions, duplicate primary keys, incorrect filter expression syntax, forgetting required scalar fields, and expecting delete to instantly reduce disk usage.
