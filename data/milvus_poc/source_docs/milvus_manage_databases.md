# Milvus Database Administration

        Source: https://milvus.io/docs/manage_databases.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: database
- document_type: administration
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes database administration in Milvus. It is a curated support document based on the official database management page.

## Database concept

A database in Milvus is a logical unit above collections. It can organize data and help isolate applications or tenants. Support engineers should use database metadata to reason about multi-tenant deployments.

## Common operations

Common database operations include create_database, list_databases, describe_database, alter_database_properties, drop_database_properties, use_database, and drop_database. A default database usually exists and should not be removed casually.

## Properties

Database properties can include database.replica.number, database.resource_groups, database.diskQuota.mb, database.max.collections, database.force.deny.writing, and database.force.deny.reading.
