# Milvus Schema and Dynamic Fields

        Source: https://milvus.io/docs/schema.md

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

This note summarizes schema design checks for Milvus support tickets. Schema errors are common when a RAG pipeline stores vectors together with metadata.

## Core schema

A collection schema defines fields, data types, primary key behavior, vector dimensions, nullable settings, and whether dynamic fields are enabled. The vector dimension must match the embedding model output.

## Dynamic field

Dynamic field support lets applications store fields not explicitly defined in the schema. It can help flexible metadata ingestion but may make validation and filter debugging harder if field names drift.

## Primary key

Primary key configuration affects insert, upsert, and delete behavior. Support engineers should check whether auto id is enabled and whether application provided ids are unique and stable.

## RAG metadata

Typical RAG metadata fields include source document id, page number, chunk id, tenant id, permission group, version, effective status, and language. These fields should be planned before indexing production documents.

## Common failures

Common schema failures include wrong vector dimension, scalar type mismatch, missing primary key, unsupported nullable behavior, and filters that reference fields stored only in dynamic JSON.
