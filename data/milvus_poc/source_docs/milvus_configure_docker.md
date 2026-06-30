# Milvus Docker Compose Configuration

        Source: https://milvus.io/docs/configure-docker.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: standalone
- document_type: configuration
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note summarizes how to adjust Milvus configuration in a Docker Compose deployment. It is a curated POC support document derived from the official configuration guide.

## Configuration file

Milvus configuration is commonly controlled through milvus.yaml or an override file such as /milvus/configs/user.yaml inside the milvus-standalone container. Configuration can cover proxy, query node, index node, data node, MinIO, etcd, log, quota, and limits.

## Restart requirement

In the documented Docker Compose deployment, configuration parameters take effect only after Milvus restarts. After changing a configuration value, restart the affected Milvus container, for example docker restart milvus-standalone.

## Common support checks

For configuration issues, verify the changed key name, YAML indentation, whether the override file was written into the correct container path, and whether the service was restarted. For log or storage settings, confirm that paths are writable from inside the container.
