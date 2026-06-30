# Milvus Quota and Limits

        Source: https://milvus.io/docs/configure_quota_limits.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: quota
- document_type: quota
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note explains quota and limit settings in Milvus. It helps distinguish quota behavior from authentication, RBAC, and physical resource exhaustion.

## Quota purpose

Quota settings can control or protect workloads by limiting write, read, or data growth behavior. In support tickets, quota symptoms may appear as rejected writes, denied reads, throttling, or errors under pressure.

## Related configuration

Quota and limit configuration may involve maximum collection numbers, disk quota, memory pressure behavior, force deny writing, force deny reading, and rate limit style controls depending on deployment and version.

## Support checks

When a client reports denied writes, check quota settings, database properties, collection limits, disk usage, memory pressure, and whether the denial is intentional protection rather than a client SDK bug.

## Difference from RBAC

RBAC answers whether a user has permission to perform an operation. Quota answers whether the system currently allows the operation under configured resource or rate constraints.

## Operational evidence

Collect configuration values, database properties, error messages, cluster resource metrics, and a time-aligned view of write rate or search rate before changing quota settings.
