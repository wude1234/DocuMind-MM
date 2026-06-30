# Milvus Load Release and Replicas

        Source: https://milvus.io/docs/load-and-release.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: query_node
- document_type: operations
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes collection load, release, and replica checks. It is useful when customers report that search fails even though data exists.

## Load

A collection or partition must be loaded before search or query traffic can be served efficiently. Loading places the required segment and index data onto query node resources.

## Release

Release removes loaded data from query node memory and releases serving resources. After release, search may fail or require loading again before serving.

## Replicas

Replica count controls how many serving copies are available for a loaded collection. More replicas can improve availability and throughput but require more query node resources.

## Support checks

For load failure, check query node capacity, resource group assignment, collection size, index status, segment state, and recent coordinator logs. For search failure, verify that the correct database and collection were loaded.

## Operational signal

Symptoms such as load timeout, insufficient memory, or uneven replica placement usually point to resource planning rather than SDK syntax.
