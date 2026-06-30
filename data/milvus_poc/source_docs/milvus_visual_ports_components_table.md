# Milvus Ports and Components Visual Reference

        Source: https://milvus.io/docs/install_standalone-docker-compose.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: networking
- document_type: visual
- product_version: latest
- source: curated_visual_poc
- permission_group: tech_support
- effective_status: active

        ## Purpose

This visual reference provides a table of Milvus ports, services, and support notes. It is designed for exact visual lookup questions that often appear in deployment support.

## Table reading guide

Port 19530 maps to Milvus gRPC through proxy or standalone. Port 9091 maps to the WebUI. Port 2379 maps to etcd client access. Port 9000 maps to MinIO S3 API, and port 9001 maps to MinIO console.

## Visual question targets

The visual table is designed to answer questions about which service uses 19530, which port exposes WebUI, which MinIO port is for S3 API, and which dependency uses 2379.
