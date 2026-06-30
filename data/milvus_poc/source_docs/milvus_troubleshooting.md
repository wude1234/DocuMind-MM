# Milvus Troubleshooting

        Source: https://milvus.io/docs/troubleshooting.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: operations
- document_type: troubleshooting
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This troubleshooting note summarizes common first checks for Milvus support issues. It is a curated POC document based on the official troubleshooting page.

## First checks

For a failed standalone deployment, check container status, docker logs, host resources, network connectivity, and whether Milvus dependencies are healthy. Key dependencies include etcd for metadata and coordination and MinIO or compatible object storage for object data.

## etcd issues

If etcd is unavailable, Milvus may fail to read or update metadata, and service startup or coordination may fail. Check etcd logs, data volume permissions, member state, and whether the etcd container is running.

## MinIO issues

If MinIO is unavailable, Milvus may have object storage errors. Check MinIO container status, credentials, endpoint configuration, bucket access, and whether the object storage path is reachable from Milvus.
