# Milvus Collection Administration

        Source: https://milvus.io/docs/manage-collections.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: collection
- document_type: administration
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes collection-level operations. It is based on the official Milvus collection documentation and rewritten for this POC dataset.

## Collection concept

A collection is the primary container for vectors and scalar fields in Milvus. It has a schema, fields, indexes, and load state. Applications search or query data from collections after inserting data and preparing indexes.

## Common operations

Common collection operations include create collection, describe collection, list collections, load collection, release collection, drop collection, and alter collection properties. Search failures may happen if a collection has not been loaded.
