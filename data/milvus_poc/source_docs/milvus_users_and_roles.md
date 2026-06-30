# Milvus Users and Roles

        Source: https://milvus.io/docs/users_and_roles.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: rbac
- document_type: security
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes Milvus users and roles for access-control questions. It is based on the official users and roles documentation and rewritten for the POC dataset.

## RBAC concept

Milvus supports role-based access control. Administrators can create users, create roles, grant privileges to roles, and assign users to roles. This helps separate administration, read, write, and application-specific permissions.

## Support checks

When a user cannot access a database, collection, or operation, verify whether authentication is enabled, whether the user exists, whether the role has the required privilege, and whether the user has been assigned to that role.
