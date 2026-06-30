# Milvus Backup and Restore Operations

        Source: https://milvus.io/docs/milvus_backup_overview.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: backup
- document_type: backup
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes backup and restore support checks for Milvus. It focuses on operational evidence rather than full backup tool syntax.

## What backup must cover

A useful Milvus backup must preserve collection metadata, segment files, index files when applicable, and object storage data. In cluster deployments, support engineers must also understand how etcd metadata and object storage snapshots relate to each other.

## Backup tool inputs

Backup operations usually need a Milvus endpoint, credentials when authentication is enabled, object storage configuration, target backup storage, and a clear list of databases or collections that should be included.

## Restore planning

Before restore, confirm the target Milvus version, destination database or collection names, object storage reachability, and whether restored data should overwrite or coexist with existing collections.

## Validation

After restore, list databases and collections, compare row counts or entity counts, load representative collections, run search smoke tests, and check whether aliases, indexes, and collection properties are restored as expected.

## Common failures

Common failures include wrong S3 credentials, missing bucket permissions, mismatched Milvus versions, restoring into the wrong database, and insufficient disk or object storage capacity.
