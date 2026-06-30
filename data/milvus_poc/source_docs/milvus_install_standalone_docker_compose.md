# Milvus Docker Compose Standalone Deployment

        Source: https://milvus.io/docs/install_standalone-docker-compose.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: standalone
- document_type: deployment
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes how a technical support engineer should verify a Milvus standalone installation created with Docker Compose. It is based on the official Milvus Docker Compose deployment guide and is rewritten for the DocuMind-MM POC dataset.

## Install and start

The deployment flow downloads the Milvus standalone Docker Compose file and starts the stack with docker compose up -d. On older systems the command may appear as docker-compose up -d, but the support recommendation is to use Docker Compose V2 when possible.

## Expected containers

After startup, the expected containers are milvus-standalone, milvus-minio, and milvus-etcd. A support engineer should use docker compose ps or docker-compose ps to confirm that these containers are Up or healthy before troubleshooting client connection issues.

## Ports and data directories

The milvus-standalone container exposes port 19530 for the Milvus service and port 9091 for the WebUI. The milvus-minio service is used for object storage, and milvus-etcd stores metadata. Local data is commonly mapped under volumes/milvus, volumes/minio, and volumes/etcd.

## Stop and cleanup

To stop the stack, run docker compose down. To remove local service data in a disposable test environment, remove the volumes directory only after confirming that no production data is needed.
