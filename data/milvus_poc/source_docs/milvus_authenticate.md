# Milvus Authentication and Token Usage

        Source: https://milvus.io/docs/authenticate.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: auth
- document_type: security
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This note explains the support workflow for Milvus user authentication. It is a curated support document based on the official Milvus authentication guide.

## Enable authentication

Authentication is controlled by the Milvus security or authorization configuration. In many examples, the key common.security.authorizationEnabled is enabled before clients are required to send credentials.

## Default credential

The default root credential used in many Milvus examples is root:Milvus. A support engineer should treat this as a bootstrap credential and recommend changing it for production environments.

## Client token

When authentication is enabled, clients usually pass a token in the username:password format, for example token="root:Milvus". Connection failures after enabling authentication often come from missing token, wrong password, or using the wrong endpoint.
