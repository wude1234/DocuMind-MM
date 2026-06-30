# Milvus Resource Group Operations

        Source: https://milvus.io/docs/manage_resource_group.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: resource_group
- document_type: resource_management
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes resource group usage for Milvus support tickets. Resource groups are important in multi-tenant or mixed workload clusters where query nodes need controlled allocation.

## Concept

A resource group is a logical group of query node resources. It can help isolate workloads, assign collections to specific serving resources, and reduce interference between high priority and low priority applications.

## Common operations

Common operations include creating resource groups, listing resource groups, describing node allocation, transferring query nodes between groups, and loading collections into a selected resource group.

## Support checks

When search latency is high for only one tenant, check which resource group serves the collection, whether enough query nodes are available, whether replicas are balanced, and whether another workload is consuming the same group.

## Failure modes

A collection may fail to load if the target resource group has insufficient query node capacity. Load can also be uneven if query nodes are not distributed as expected across resource groups.

## Interview value

For an enterprise RAG project, resource groups create realistic metadata filters because the same product document may be relevant only to an operations engineer or a tenant isolation scenario.
