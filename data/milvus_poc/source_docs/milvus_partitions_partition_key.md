# Milvus Partitions and Partition Key

        Source: https://milvus.io/docs/use-partition-key.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: partition
- document_type: partition
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note explains how support engineers distinguish manual partitions from partition key behavior in Milvus. The distinction is a common source of customer confusion.

## Manual partitions

Manual partitions let applications organize collection data into named partitions. Search can target selected partitions when the application knows which subset of data is relevant.

## Partition key

A partition key uses a scalar field to route entities into partitions automatically. It is useful for tenant, category, or shard-like access patterns when filtering by that key is common.

## Search behavior

When a query includes a filter on the partition key field, Milvus can limit the search scope more effectively. Without a matching filter, the system may need to search broader data.

## Support checks

Check whether the schema actually defines a partition key, whether the filter uses the same field, whether the field type matches the expression, and whether too many small partitions are hurting management overhead.

## Difference from database

A database is a logical namespace above collections. A partition is a subdivision inside a collection. A partition key is a routing mechanism based on a field value.
