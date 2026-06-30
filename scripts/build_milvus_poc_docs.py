from __future__ import annotations

import argparse
import json
from pathlib import Path
from textwrap import dedent

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Flowable, PageBreak, Paragraph, Preformatted, SimpleDocTemplate, Spacer


DOCS = [
    {
        "doc_id": "milvus_install_standalone_docker_compose",
        "title": "Milvus Docker Compose Standalone Deployment",
        "source_url": "https://milvus.io/docs/install_standalone-docker-compose.md",
        "metadata": {
            "product": "Milvus",
            "component": "standalone",
            "document_type": "deployment",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes how a technical support engineer should verify a Milvus standalone installation created with Docker Compose. It is based on the official Milvus Docker Compose deployment guide and is rewritten for the DocuMind-MM POC dataset.",
            ),
            (
                "Install and start",
                "The deployment flow downloads the Milvus standalone Docker Compose file and starts the stack with docker compose up -d. On older systems the command may appear as docker-compose up -d, but the support recommendation is to use Docker Compose V2 when possible.",
            ),
            (
                "Expected containers",
                "After startup, the expected containers are milvus-standalone, milvus-minio, and milvus-etcd. A support engineer should use docker compose ps or docker-compose ps to confirm that these containers are Up or healthy before troubleshooting client connection issues.",
            ),
            (
                "Ports and data directories",
                "The milvus-standalone container exposes port 19530 for the Milvus service and port 9091 for the WebUI. The milvus-minio service is used for object storage, and milvus-etcd stores metadata. Local data is commonly mapped under volumes/milvus, volumes/minio, and volumes/etcd.",
            ),
            (
                "Stop and cleanup",
                "To stop the stack, run docker compose down. To remove local service data in a disposable test environment, remove the volumes directory only after confirming that no production data is needed.",
            ),
        ],
    },
    {
        "doc_id": "milvus_configure_docker",
        "title": "Milvus Docker Compose Configuration",
        "source_url": "https://milvus.io/docs/configure-docker.md",
        "metadata": {
            "product": "Milvus",
            "component": "standalone",
            "document_type": "configuration",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes how to adjust Milvus configuration in a Docker Compose deployment. It is a curated POC support document derived from the official configuration guide.",
            ),
            (
                "Configuration file",
                "Milvus configuration is commonly controlled through milvus.yaml or an override file such as /milvus/configs/user.yaml inside the milvus-standalone container. Configuration can cover proxy, query node, index node, data node, MinIO, etcd, log, quota, and limits.",
            ),
            (
                "Restart requirement",
                "In the documented Docker Compose deployment, configuration parameters take effect only after Milvus restarts. After changing a configuration value, restart the affected Milvus container, for example docker restart milvus-standalone.",
            ),
            (
                "Common support checks",
                "For configuration issues, verify the changed key name, YAML indentation, whether the override file was written into the correct container path, and whether the service was restarted. For log or storage settings, confirm that paths are writable from inside the container.",
            ),
        ],
    },
    {
        "doc_id": "milvus_authenticate",
        "title": "Milvus Authentication and Token Usage",
        "source_url": "https://milvus.io/docs/authenticate.md",
        "metadata": {
            "product": "Milvus",
            "component": "auth",
            "document_type": "security",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note explains the support workflow for Milvus user authentication. It is a curated support document based on the official Milvus authentication guide.",
            ),
            (
                "Enable authentication",
                "Authentication is controlled by the Milvus security or authorization configuration. In many examples, the key common.security.authorizationEnabled is enabled before clients are required to send credentials.",
            ),
            (
                "Default credential",
                "The default root credential used in many Milvus examples is root:Milvus. A support engineer should treat this as a bootstrap credential and recommend changing it for production environments.",
            ),
            (
                "Client token",
                "When authentication is enabled, clients usually pass a token in the username:password format, for example token=\"root:Milvus\". Connection failures after enabling authentication often come from missing token, wrong password, or using the wrong endpoint.",
            ),
        ],
    },
    {
        "doc_id": "milvus_users_and_roles",
        "title": "Milvus Users and Roles",
        "source_url": "https://milvus.io/docs/users_and_roles.md",
        "metadata": {
            "product": "Milvus",
            "component": "rbac",
            "document_type": "security",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes Milvus users and roles for access-control questions. It is based on the official users and roles documentation and rewritten for the POC dataset.",
            ),
            (
                "RBAC concept",
                "Milvus supports role-based access control. Administrators can create users, create roles, grant privileges to roles, and assign users to roles. This helps separate administration, read, write, and application-specific permissions.",
            ),
            (
                "Support checks",
                "When a user cannot access a database, collection, or operation, verify whether authentication is enabled, whether the user exists, whether the role has the required privilege, and whether the user has been assigned to that role.",
            ),
        ],
    },
    {
        "doc_id": "milvus_single_vector_search",
        "title": "Milvus Basic Vector Search",
        "source_url": "https://milvus.io/docs/single-vector-search.md",
        "metadata": {
            "product": "Milvus",
            "component": "vector_search",
            "document_type": "search",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes basic vector search concepts for support questions. It is based on the official single-vector search documentation and rewritten for POC use.",
            ),
            (
                "Core inputs",
                "A basic vector search targets a collection and a vector field. Common inputs include the query vector, anns_field or vector field name, limit, output fields, and optional filter expressions. The limit parameter controls how many top search results are returned.",
            ),
            (
                "Support checks",
                "If search returns unexpected results, verify that the collection exists, data has been inserted, the collection is loaded, the vector dimension matches the field schema, and the metric_type is compatible with the index and query vectors.",
            ),
        ],
    },
    {
        "doc_id": "milvus_hybrid_search",
        "title": "Milvus Hybrid Search",
        "source_url": "https://milvus.io/docs/hybrid_search_with_milvus.md",
        "metadata": {
            "product": "Milvus",
            "component": "hybrid_search",
            "document_type": "search",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes hybrid search support questions. It is a curated version of the official Milvus hybrid search guide for the DocuMind-MM POC dataset.",
            ),
            (
                "Why hybrid search",
                "Hybrid search is used when a query needs more than one retrieval signal, such as dense vector similarity plus sparse or lexical matching, or multiple vector fields in the same collection. It is useful when semantic similarity alone does not capture all relevance signals.",
            ),
            (
                "Reranking",
                "Hybrid search may combine results from multiple retrieval paths. A ranker or reranker is used to merge and order candidates from these paths. Support engineers should check whether the application selected the correct vector fields, metric types, and ranker parameters.",
            ),
            (
                "Difference from basic search",
                "Basic vector search usually searches one vector field with one query vector. Hybrid search handles multiple retrieval requests and fuses their scores or reranks the candidates to produce a final result list.",
            ),
        ],
    },
    {
        "doc_id": "milvus_troubleshooting",
        "title": "Milvus Troubleshooting",
        "source_url": "https://milvus.io/docs/troubleshooting.md",
        "metadata": {
            "product": "Milvus",
            "component": "operations",
            "document_type": "troubleshooting",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This troubleshooting note summarizes common first checks for Milvus support issues. It is a curated POC document based on the official troubleshooting page.",
            ),
            (
                "First checks",
                "For a failed standalone deployment, check container status, docker logs, host resources, network connectivity, and whether Milvus dependencies are healthy. Key dependencies include etcd for metadata and coordination and MinIO or compatible object storage for object data.",
            ),
            (
                "etcd issues",
                "If etcd is unavailable, Milvus may fail to read or update metadata, and service startup or coordination may fail. Check etcd logs, data volume permissions, member state, and whether the etcd container is running.",
            ),
            (
                "MinIO issues",
                "If MinIO is unavailable, Milvus may have object storage errors. Check MinIO container status, credentials, endpoint configuration, bucket access, and whether the object storage path is reachable from Milvus.",
            ),
        ],
    },
    {
        "doc_id": "milvus_manage_databases",
        "title": "Milvus Database Administration",
        "source_url": "https://milvus.io/docs/manage_databases.md",
        "metadata": {
            "product": "Milvus",
            "component": "database",
            "document_type": "administration",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes database administration in Milvus. It is a curated support document based on the official database management page.",
            ),
            (
                "Database concept",
                "A database in Milvus is a logical unit above collections. It can organize data and help isolate applications or tenants. Support engineers should use database metadata to reason about multi-tenant deployments.",
            ),
            (
                "Common operations",
                "Common database operations include create_database, list_databases, describe_database, alter_database_properties, drop_database_properties, use_database, and drop_database. A default database usually exists and should not be removed casually.",
            ),
            (
                "Properties",
                "Database properties can include database.replica.number, database.resource_groups, database.diskQuota.mb, database.max.collections, database.force.deny.writing, and database.force.deny.reading.",
            ),
        ],
    },
    {
        "doc_id": "milvus_manage_collections",
        "title": "Milvus Collection Administration",
        "source_url": "https://milvus.io/docs/manage-collections.md",
        "metadata": {
            "product": "Milvus",
            "component": "collection",
            "document_type": "administration",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes collection-level operations. It is based on the official Milvus collection documentation and rewritten for this POC dataset.",
            ),
            (
                "Collection concept",
                "A collection is the primary container for vectors and scalar fields in Milvus. It has a schema, fields, indexes, and load state. Applications search or query data from collections after inserting data and preparing indexes.",
            ),
            (
                "Common operations",
                "Common collection operations include create collection, describe collection, list collections, load collection, release collection, drop collection, and alter collection properties. Search failures may happen if a collection has not been loaded.",
            ),
        ],
    },
    {
        "doc_id": "milvus_index_vector_fields",
        "title": "Milvus Vector Index Fields",
        "source_url": "https://milvus.io/docs/index-vector-fields.md",
        "metadata": {
            "product": "Milvus",
            "component": "index",
            "document_type": "index",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes vector index configuration concepts for support questions. It is a curated POC document based on the official vector index documentation.",
            ),
            (
                "Index parameters",
                "When creating an index on a vector field, applications specify an index_type and metric_type. The index_type describes the indexing algorithm or structure. The metric_type describes how vector distance or similarity is calculated.",
            ),
            (
                "Support checks",
                "If search quality or performance is poor, verify that the index exists, the index_type is suitable for the vector field, the metric_type matches how embeddings were produced, and the collection has been loaded after index creation.",
            ),
        ],
    },
]


DOCS.extend([
    {
        "doc_id": "milvus_install_cluster_helm",
        "title": "Milvus Cluster Deployment with Helm",
        "source_url": "https://milvus.io/docs/install_cluster-helm.md",
        "metadata": {
            "product": "Milvus",
            "component": "cluster",
            "document_type": "deployment",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes the checks a technical support engineer should perform for a Milvus cluster deployed on Kubernetes with Helm. It is rewritten for the DocuMind-MM POC dataset and keeps the operational terms needed for retrieval evaluation.",
            ),
            (
                "Deployment flow",
                "The common flow is to add the Milvus Helm repository, update chart metadata, prepare a values.yaml file, and run helm install against a Kubernetes namespace. The values file controls replicas, dependencies, storage classes, service exposure, and resource limits.",
            ),
            (
                "Core pods",
                "A cluster deployment commonly contains proxy, rootcoord, querycoord, querynode, indexcoord, indexnode, datacoord, datanode, and streaming or message queue related services. Support engineers should compare expected pods with kubectl get pods before checking application code.",
            ),
            (
                "External dependencies",
                "Milvus cluster mode depends on metadata storage, object storage, and a message queue. In many private deployments these dependencies are etcd, MinIO or S3 compatible storage, and Pulsar, Kafka, or Woodpecker depending on the selected architecture and version.",
            ),
            (
                "Service exposure",
                "Client traffic reaches Milvus through the proxy service. For connection issues, check the Kubernetes service type, load balancer status, node port mapping, DNS name, firewall rules, and whether port 19530 is reachable from the client network.",
            ),
            (
                "Acceptance checks",
                "A deployment is not considered ready until pods are Running, the proxy endpoint is reachable, the health check succeeds, object storage credentials are valid, etcd is healthy, and basic create collection plus search smoke tests can run successfully.",
            ),
        ],
    },
    {
        "doc_id": "milvus_configure_helm_values",
        "title": "Milvus Helm Values Configuration",
        "source_url": "https://milvus.io/docs/configure-helm.md",
        "metadata": {
            "product": "Milvus",
            "component": "cluster",
            "document_type": "configuration",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note describes how support engineers reason about Milvus configuration in Helm deployments. It is a curated POC document based on the official Helm configuration guidance.",
            ),
            (
                "values.yaml role",
                "In a Helm deployment, values.yaml is the main configuration entry. It can control image tags, component replicas, resources, node selectors, affinity, tolerations, service settings, persistence, external object storage, etcd, and message queue options.",
            ),
            (
                "Upgrade behavior",
                "After changing values.yaml, the normal action is helm upgrade rather than editing running pods directly. Direct pod edits are temporary and may be lost after a restart, rollout, or chart upgrade.",
            ),
            (
                "Common mistakes",
                "Frequent configuration mistakes include wrong indentation, stale chart values, using a wrong namespace, applying a setting to the wrong component, and forgetting to verify the effective rendered manifest with helm template or helm get values.",
            ),
            (
                "Resource requests",
                "When tuning CPU and memory, check both requests and limits. Too small requests can lead to scheduling contention, while too strict limits can cause OOMKilled containers or throttled query performance under load.",
            ),
            (
                "Support evidence",
                "Useful evidence includes the values.yaml diff, helm release name, chart version, image tag, kubectl describe pod output, recent events, and logs from the affected Milvus component.",
            ),
        ],
    },
    {
        "doc_id": "milvus_upgrade_cluster_helm",
        "title": "Milvus Cluster Upgrade with Helm",
        "source_url": "https://milvus.io/docs/upgrade_milvus_cluster-helm.md",
        "metadata": {
            "product": "Milvus",
            "component": "cluster",
            "document_type": "upgrade",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes upgrade planning for Milvus clusters deployed with Helm. It is designed for support tickets where a customer asks how to upgrade without losing data or service visibility.",
            ),
            (
                "Pre-upgrade checklist",
                "Before an upgrade, record the current Milvus version, Helm chart version, values.yaml, storage endpoints, message queue settings, and custom configuration. Confirm that backups and rollback notes are available before changing production clusters.",
            ),
            (
                "Compatibility checks",
                "Check version compatibility across Milvus, the Helm chart, etcd, object storage, message queue, SDK clients, and any backup tools. A support engineer should avoid mixing unverified chart values from different major versions.",
            ),
            (
                "Upgrade action",
                "The operational action is normally helm upgrade with the target chart version and a reviewed values.yaml. During the rollout, watch pod restarts, readiness probes, service endpoints, and errors from proxy, coordinators, query nodes, and data nodes.",
            ),
            (
                "Post-upgrade validation",
                "After the upgrade, run health checks, confirm collection metadata, load a representative collection, run search and query smoke tests, check logs, and compare latency or error rate with the pre-upgrade baseline.",
            ),
            (
                "Rollback notes",
                "Rollback is safer when the exact previous chart, values.yaml, image tags, and backup state are known. If metadata or storage schema migration happened, do not assume a rollback is safe without checking version-specific notes.",
            ),
        ],
    },
    {
        "doc_id": "milvus_backup_restore",
        "title": "Milvus Backup and Restore Operations",
        "source_url": "https://milvus.io/docs/milvus_backup_overview.md",
        "metadata": {
            "product": "Milvus",
            "component": "backup",
            "document_type": "backup",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes backup and restore support checks for Milvus. It focuses on operational evidence rather than full backup tool syntax.",
            ),
            (
                "What backup must cover",
                "A useful Milvus backup must preserve collection metadata, segment files, index files when applicable, and object storage data. In cluster deployments, support engineers must also understand how etcd metadata and object storage snapshots relate to each other.",
            ),
            (
                "Backup tool inputs",
                "Backup operations usually need a Milvus endpoint, credentials when authentication is enabled, object storage configuration, target backup storage, and a clear list of databases or collections that should be included.",
            ),
            (
                "Restore planning",
                "Before restore, confirm the target Milvus version, destination database or collection names, object storage reachability, and whether restored data should overwrite or coexist with existing collections.",
            ),
            (
                "Validation",
                "After restore, list databases and collections, compare row counts or entity counts, load representative collections, run search smoke tests, and check whether aliases, indexes, and collection properties are restored as expected.",
            ),
            (
                "Common failures",
                "Common failures include wrong S3 credentials, missing bucket permissions, mismatched Milvus versions, restoring into the wrong database, and insufficient disk or object storage capacity.",
            ),
        ],
    },
    {
        "doc_id": "milvus_monitoring_alerts",
        "title": "Milvus Monitoring and Alerting",
        "source_url": "https://milvus.io/docs/monitor.md",
        "metadata": {
            "product": "Milvus",
            "component": "observability",
            "document_type": "observability",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes monitoring evidence for Milvus incidents. It is intended for support workflows where logs alone are not enough to explain latency, load failure, or resource pressure.",
            ),
            (
                "Metric categories",
                "Useful metrics include request rate, error rate, request latency, search latency, query latency, insert throughput, flush latency, compaction progress, segment count, memory usage, CPU usage, disk usage, and object storage errors.",
            ),
            (
                "Component view",
                "Milvus incidents should be inspected by component. Proxy metrics reflect client traffic, query node metrics reflect search and query serving, data node metrics reflect ingestion and flush, and coordinator metrics reflect metadata scheduling decisions.",
            ),
            (
                "Alert examples",
                "Common alerts include high p95 or p99 latency, rising error rate, OOMKilled pods, failed load, too many sealed segments, failed compaction, object storage access errors, and etcd leader or quorum instability.",
            ),
            (
                "Dashboard evidence",
                "A good support ticket should include the time window, affected collection, deployment topology, dashboards, pod restarts, Kubernetes events, and logs aligned to the same time range.",
            ),
            (
                "Triage rule",
                "When an incident involves both high latency and high resource usage, first determine whether the bottleneck is query serving, ingestion, indexing, object storage, or cluster scheduling.",
            ),
        ],
    },
    {
        "doc_id": "milvus_resource_groups",
        "title": "Milvus Resource Group Operations",
        "source_url": "https://milvus.io/docs/manage_resource_group.md",
        "metadata": {
            "product": "Milvus",
            "component": "resource_group",
            "document_type": "resource_management",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes resource group usage for Milvus support tickets. Resource groups are important in multi-tenant or mixed workload clusters where query nodes need controlled allocation.",
            ),
            (
                "Concept",
                "A resource group is a logical group of query node resources. It can help isolate workloads, assign collections to specific serving resources, and reduce interference between high priority and low priority applications.",
            ),
            (
                "Common operations",
                "Common operations include creating resource groups, listing resource groups, describing node allocation, transferring query nodes between groups, and loading collections into a selected resource group.",
            ),
            (
                "Support checks",
                "When search latency is high for only one tenant, check which resource group serves the collection, whether enough query nodes are available, whether replicas are balanced, and whether another workload is consuming the same group.",
            ),
            (
                "Failure modes",
                "A collection may fail to load if the target resource group has insufficient query node capacity. Load can also be uneven if query nodes are not distributed as expected across resource groups.",
            ),
            (
                "Interview value",
                "For an enterprise RAG project, resource groups create realistic metadata filters because the same product document may be relevant only to an operations engineer or a tenant isolation scenario.",
            ),
        ],
    },
    {
        "doc_id": "milvus_quota_and_limits",
        "title": "Milvus Quota and Limits",
        "source_url": "https://milvus.io/docs/configure_quota_limits.md",
        "metadata": {
            "product": "Milvus",
            "component": "quota",
            "document_type": "quota",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note explains quota and limit settings in Milvus. It helps distinguish quota behavior from authentication, RBAC, and physical resource exhaustion.",
            ),
            (
                "Quota purpose",
                "Quota settings can control or protect workloads by limiting write, read, or data growth behavior. In support tickets, quota symptoms may appear as rejected writes, denied reads, throttling, or errors under pressure.",
            ),
            (
                "Related configuration",
                "Quota and limit configuration may involve maximum collection numbers, disk quota, memory pressure behavior, force deny writing, force deny reading, and rate limit style controls depending on deployment and version.",
            ),
            (
                "Support checks",
                "When a client reports denied writes, check quota settings, database properties, collection limits, disk usage, memory pressure, and whether the denial is intentional protection rather than a client SDK bug.",
            ),
            (
                "Difference from RBAC",
                "RBAC answers whether a user has permission to perform an operation. Quota answers whether the system currently allows the operation under configured resource or rate constraints.",
            ),
            (
                "Operational evidence",
                "Collect configuration values, database properties, error messages, cluster resource metrics, and a time-aligned view of write rate or search rate before changing quota settings.",
            ),
        ],
    },
    {
        "doc_id": "milvus_bulk_import",
        "title": "Milvus Bulk Import Workflow",
        "source_url": "https://milvus.io/docs/import-data.md",
        "metadata": {
            "product": "Milvus",
            "component": "data_ingestion",
            "document_type": "ingestion",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes support checks for bulk importing data into Milvus. Bulk import is useful when customers need to load large prepared datasets rather than insert records one by one.",
            ),
            (
                "Input files",
                "Bulk import requires prepared files that match the target collection schema. The files normally contain vector fields and scalar fields, and support engineers should check vector dimension, field names, nullable fields, primary key behavior, and data type compatibility.",
            ),
            (
                "Object storage path",
                "Import jobs often read source files from object storage. For failures, verify bucket permissions, object path, endpoint, access key, secret key, network connectivity, and whether the Milvus components can reach the storage service.",
            ),
            (
                "Job lifecycle",
                "A support engineer should track import job submission, progress, failed reason, and final state. After import completes, the collection may still require index creation or loading before search traffic is served.",
            ),
            (
                "Validation",
                "Validate import by checking entity count, sampling scalar fields, loading the collection, and running a search query with known vectors or expected metadata filters.",
            ),
            (
                "Common mistakes",
                "Common mistakes include wrong vector dimension, missing required scalar field, incompatible file format, object storage permission denial, and importing into the wrong database or collection.",
            ),
        ],
    },
    {
        "doc_id": "milvus_insert_upsert_delete",
        "title": "Milvus Insert Upsert and Delete",
        "source_url": "https://milvus.io/docs/insert-update-delete.md",
        "metadata": {
            "product": "Milvus",
            "component": "data_mutation",
            "document_type": "mutation",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes data mutation behavior for Milvus applications. It helps diagnose questions about insert, upsert, delete, primary keys, and data visibility.",
            ),
            (
                "Insert",
                "Insert adds new entities to a collection. The input must match the collection schema, including vector dimension, scalar fields, primary key requirements, and dynamic field behavior if enabled.",
            ),
            (
                "Upsert",
                "Upsert is used when an application wants to insert new entities or replace entities with the same primary key. Support engineers should check whether the collection uses automatic or manual primary keys and whether the SDK version supports the expected behavior.",
            ),
            (
                "Delete",
                "Delete removes entities that match primary keys or filter expressions. Deleted entities may not immediately reduce physical storage until compaction or background maintenance reclaims space.",
            ),
            (
                "Visibility",
                "If a customer says newly inserted data cannot be searched, check flush behavior, consistency level, collection load state, index state, and whether the query filter excludes the new data.",
            ),
            (
                "Common mistakes",
                "Common mistakes include mismatched vector dimensions, duplicate primary keys, incorrect filter expression syntax, forgetting required scalar fields, and expecting delete to instantly reduce disk usage.",
            ),
        ],
    },
    {
        "doc_id": "milvus_partitions_partition_key",
        "title": "Milvus Partitions and Partition Key",
        "source_url": "https://milvus.io/docs/use-partition-key.md",
        "metadata": {
            "product": "Milvus",
            "component": "partition",
            "document_type": "partition",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note explains how support engineers distinguish manual partitions from partition key behavior in Milvus. The distinction is a common source of customer confusion.",
            ),
            (
                "Manual partitions",
                "Manual partitions let applications organize collection data into named partitions. Search can target selected partitions when the application knows which subset of data is relevant.",
            ),
            (
                "Partition key",
                "A partition key uses a scalar field to route entities into partitions automatically. It is useful for tenant, category, or shard-like access patterns when filtering by that key is common.",
            ),
            (
                "Search behavior",
                "When a query includes a filter on the partition key field, Milvus can limit the search scope more effectively. Without a matching filter, the system may need to search broader data.",
            ),
            (
                "Support checks",
                "Check whether the schema actually defines a partition key, whether the filter uses the same field, whether the field type matches the expression, and whether too many small partitions are hurting management overhead.",
            ),
            (
                "Difference from database",
                "A database is a logical namespace above collections. A partition is a subdivision inside a collection. A partition key is a routing mechanism based on a field value.",
            ),
        ],
    },
    {
        "doc_id": "milvus_scalar_filtering",
        "title": "Milvus Scalar Filtering Rules",
        "source_url": "https://milvus.io/docs/filtered-search.md",
        "metadata": {
            "product": "Milvus",
            "component": "filtering",
            "document_type": "filtering",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note summarizes scalar filtering in Milvus search and query operations. It is important for RAG systems that need permission, tenant, language, or version filters.",
            ),
            (
                "Filter expression",
                "Milvus supports filter expressions over scalar fields. Applications commonly filter by id, tenant_id, category, timestamp, language, status, or other metadata fields before or during vector search.",
            ),
            (
                "Operators",
                "Filter expressions may use comparison operators, boolean logic, in-list checks, string matching, JSON field access, or array related conditions depending on field type and version.",
            ),
            (
                "Support checks",
                "When filtering returns zero results, verify the field name, field type, quoted string values, case sensitivity, expression syntax, whether data was inserted with the expected metadata, and whether the target collection is loaded.",
            ),
            (
                "RAG relevance",
                "In enterprise RAG, scalar filters are often mandatory. A support assistant should not return private tenant documents, deprecated product versions, or documents outside the user's permission group.",
            ),
            (
                "Debug evidence",
                "Collect the exact filter expression, target collection schema, sample inserted rows, SDK request payload, and a query without the filter to separate retrieval problems from filter problems.",
            ),
        ],
    },
    {
        "doc_id": "milvus_consistency_levels",
        "title": "Milvus Consistency Levels",
        "source_url": "https://milvus.io/docs/consistency.md",
        "metadata": {
            "product": "Milvus",
            "component": "consistency",
            "document_type": "consistency",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note helps support engineers answer questions about read visibility after insert, upsert, delete, or flush operations in Milvus.",
            ),
            (
                "Consistency idea",
                "Consistency level controls how strict read visibility should be. A stronger level may wait for more recent writes to become visible, while a weaker level may favor lower latency or higher throughput.",
            ),
            (
                "Common levels",
                "Milvus deployments may expose consistency choices such as Strong, Bounded, Session, or Eventually depending on SDK and version. The application should choose a level that matches its freshness and latency requirement.",
            ),
            (
                "Support symptom",
                "A common symptom is that inserted data is not immediately visible in search results. This can involve consistency level, flush timing, load state, query node progress, or filter conditions.",
            ),
            (
                "Triage",
                "Ask whether the problem happens only immediately after writes, whether the same primary key can be queried later, whether flush was called, whether the collection is loaded, and what consistency level the client uses.",
            ),
            (
                "Tradeoff",
                "For support explanations, frame consistency as a freshness and latency tradeoff rather than as an indexing bug unless evidence points to index or ingestion failure.",
            ),
        ],
    },
    {
        "doc_id": "milvus_load_release_replicas",
        "title": "Milvus Load Release and Replicas",
        "source_url": "https://milvus.io/docs/load-and-release.md",
        "metadata": {
            "product": "Milvus",
            "component": "query_node",
            "document_type": "operations",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes collection load, release, and replica checks. It is useful when customers report that search fails even though data exists.",
            ),
            (
                "Load",
                "A collection or partition must be loaded before search or query traffic can be served efficiently. Loading places the required segment and index data onto query node resources.",
            ),
            (
                "Release",
                "Release removes loaded data from query node memory and releases serving resources. After release, search may fail or require loading again before serving.",
            ),
            (
                "Replicas",
                "Replica count controls how many serving copies are available for a loaded collection. More replicas can improve availability and throughput but require more query node resources.",
            ),
            (
                "Support checks",
                "For load failure, check query node capacity, resource group assignment, collection size, index status, segment state, and recent coordinator logs. For search failure, verify that the correct database and collection were loaded.",
            ),
            (
                "Operational signal",
                "Symptoms such as load timeout, insufficient memory, or uneven replica placement usually point to resource planning rather than SDK syntax.",
            ),
        ],
    },
    {
        "doc_id": "milvus_compaction",
        "title": "Milvus Compaction and Storage Reclaim",
        "source_url": "https://milvus.io/docs/compact-data.md",
        "metadata": {
            "product": "Milvus",
            "component": "maintenance",
            "document_type": "maintenance",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note explains compaction in Milvus. It is often needed when customers expect delete operations to immediately reduce storage usage.",
            ),
            (
                "Compaction role",
                "Compaction reorganizes or merges segment data and can help reclaim storage after deletes or reduce the number of small segments. It is part of background maintenance rather than a client-side delete confirmation.",
            ),
            (
                "Delete relationship",
                "Delete marks entities as removed logically. Physical storage may remain until compaction and garbage collection style maintenance complete. This is why disk usage may not fall immediately after a delete.",
            ),
            (
                "Support checks",
                "When storage does not shrink, check delete volume, compaction configuration, compaction progress, segment count, object storage lifecycle policy, and whether enough time has passed for background tasks.",
            ),
            (
                "Search impact",
                "Too many small segments can affect search overhead, loading behavior, and compaction pressure. Support engineers should correlate segment count with ingestion patterns and query latency.",
            ),
            (
                "Evidence",
                "Useful evidence includes segment statistics, compaction logs, object storage usage over time, delete request timestamps, and collection or partition names involved.",
            ),
        ],
    },
    {
        "doc_id": "milvus_schema_dynamic_fields",
        "title": "Milvus Schema and Dynamic Fields",
        "source_url": "https://milvus.io/docs/schema.md",
        "metadata": {
            "product": "Milvus",
            "component": "schema",
            "document_type": "schema",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes schema design checks for Milvus support tickets. Schema errors are common when a RAG pipeline stores vectors together with metadata.",
            ),
            (
                "Core schema",
                "A collection schema defines fields, data types, primary key behavior, vector dimensions, nullable settings, and whether dynamic fields are enabled. The vector dimension must match the embedding model output.",
            ),
            (
                "Dynamic field",
                "Dynamic field support lets applications store fields not explicitly defined in the schema. It can help flexible metadata ingestion but may make validation and filter debugging harder if field names drift.",
            ),
            (
                "Primary key",
                "Primary key configuration affects insert, upsert, and delete behavior. Support engineers should check whether auto id is enabled and whether application provided ids are unique and stable.",
            ),
            (
                "RAG metadata",
                "Typical RAG metadata fields include source document id, page number, chunk id, tenant id, permission group, version, effective status, and language. These fields should be planned before indexing production documents.",
            ),
            (
                "Common failures",
                "Common schema failures include wrong vector dimension, scalar type mismatch, missing primary key, unsupported nullable behavior, and filters that reference fields stored only in dynamic JSON.",
            ),
        ],
    },
    {
        "doc_id": "milvus_json_array_fields",
        "title": "Milvus JSON and Array Fields",
        "source_url": "https://milvus.io/docs/use-json-fields.md",
        "metadata": {
            "product": "Milvus",
            "component": "schema",
            "document_type": "schema",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note explains JSON and array fields for metadata-rich Milvus applications. It is useful when customers store tags, attributes, ACL lists, or nested metadata.",
            ),
            (
                "JSON fields",
                "JSON fields store structured attributes that may not fit a fixed scalar column. They are convenient for flexible metadata, but support engineers must check whether the filter expression uses the correct JSON path and compatible value type.",
            ),
            (
                "Array fields",
                "Array fields can store multiple values such as tags, labels, or category ids. Array filtering requires operators or expressions that match the field type and expected containment behavior.",
            ),
            (
                "RAG examples",
                "A RAG system may use JSON metadata for document attributes and array fields for permission groups, product tags, language variants, or supported versions.",
            ),
            (
                "Debug checks",
                "If JSON or array filtering returns no results, verify inserted sample values, field declaration, expression syntax, quote style, array element type, and whether the SDK serializes the payload as expected.",
            ),
            (
                "Design warning",
                "Use explicit scalar fields for high-frequency filters when possible. Highly dynamic JSON can make performance tuning, validation, and explainability harder in enterprise search systems.",
            ),
        ],
    },
    {
        "doc_id": "milvus_full_text_search",
        "title": "Milvus Full Text Search",
        "source_url": "https://milvus.io/docs/full-text-search.md",
        "metadata": {
            "product": "Milvus",
            "component": "search",
            "document_type": "search",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This note summarizes full text search concepts for Milvus support scenarios. It helps explain why lexical search can complement dense vector search in RAG.",
            ),
            (
                "Lexical signal",
                "Full text search uses tokenization and lexical matching over text fields. It is valuable when exact product names, error codes, command names, or configuration keys must be matched precisely.",
            ),
            (
                "Hybrid retrieval",
                "A RAG application may combine dense vector search, sparse lexical search, full text search, and reranking. Dense retrieval handles semantic similarity, while lexical retrieval protects exact terminology.",
            ),
            (
                "Support checks",
                "When full text search misses a term, check analyzer configuration, tokenization behavior, language, case normalization, indexed field, inserted text, and whether the query term is filtered out.",
            ),
            (
                "Examples",
                "Queries containing common.security.authorizationEnabled, docker compose up -d, OOMKilled, or metric_type are good examples where lexical signals can help retrieval quality.",
            ),
            (
                "RAG evaluation",
                "For enterprise RAG evaluation, include questions with exact configuration keys and error messages so a pure semantic retriever cannot look better than it really is.",
            ),
        ],
    },
    {
        "doc_id": "milvus_range_search",
        "title": "Milvus Range Search",
        "source_url": "https://milvus.io/docs/range-search.md",
        "metadata": {
            "product": "Milvus",
            "component": "search",
            "document_type": "search",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support note explains range search. Range search is different from a normal top-k search because it returns results within a distance or score boundary.",
            ),
            (
                "Top-k versus range",
                "Top-k search asks for the nearest fixed number of results. Range search asks for results whose distance or similarity is inside a configured radius or range filter.",
            ),
            (
                "Parameters",
                "Range search uses parameters such as radius and range_filter depending on metric type and SDK. Support engineers should check whether the relation between radius, range_filter, and metric direction is correct.",
            ),
            (
                "Use cases",
                "Range search is useful when an application needs all sufficiently similar items, threshold-based deduplication, anomaly checks, or a controlled similarity boundary rather than a fixed result count.",
            ),
            (
                "Common mistakes",
                "Common mistakes include using a threshold that is too strict, mixing up distance and similarity direction, forgetting metric_type, and expecting range search to always return the same count as top-k.",
            ),
            (
                "Debug evidence",
                "Collect the metric type, index type, query vector sample, radius, range_filter, top-k baseline result, and whether scalar filters are also applied.",
            ),
        ],
    },
    {
        "doc_id": "milvus_troubleshoot_search_quality",
        "title": "Milvus Search Quality Troubleshooting",
        "source_url": "https://milvus.io/docs/single-vector-search.md",
        "metadata": {
            "product": "Milvus",
            "component": "search_quality",
            "document_type": "troubleshooting",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This support playbook addresses cases where search works but results are poor, unstable, or not aligned with user expectations.",
            ),
            (
                "Embedding checks",
                "First verify that the query vector and indexed vectors are produced by the same embedding model, preprocessing pipeline, vector dimension, normalization strategy, and language handling rules.",
            ),
            (
                "Index checks",
                "Check index_type, metric_type, index build status, and whether the collection was loaded after index creation. A wrong metric_type can make relevant vectors rank poorly even when the application code is correct.",
            ),
            (
                "Data checks",
                "Check whether the expected entity was inserted, whether metadata filters exclude it, whether it belongs to the selected database, collection, or partition, and whether deleted or stale records are being compared.",
            ),
            (
                "Evaluation method",
                "For a RAG system, evaluate search quality with labeled questions, expected document ids, expected pages, answer terms, and failure categories rather than relying on a single demo query.",
            ),
            (
                "Common conclusion",
                "Poor search quality is often a pipeline issue involving embeddings, metadata, filters, or metrics. It should not be blamed on Milvus storage until those layers are checked.",
            ),
        ],
    },
    {
        "doc_id": "milvus_troubleshoot_latency",
        "title": "Milvus Latency Troubleshooting",
        "source_url": "https://milvus.io/docs/performance_faq.md",
        "metadata": {
            "product": "Milvus",
            "component": "performance",
            "document_type": "performance",
            "product_version": "latest",
            "source": "official_docs",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This playbook summarizes latency troubleshooting for Milvus support tickets. It focuses on finding the bottleneck before changing index or cluster settings.",
            ),
            (
                "Latency breakdown",
                "Break latency into client time, network time, proxy time, query scheduling, query node execution, segment loading, scalar filtering, reranking in the application, and downstream LLM generation if the workload is RAG.",
            ),
            (
                "Common causes",
                "Common causes include cold collection load, insufficient query node memory, too many small segments, expensive scalar filters, high concurrent search load, object storage pressure, CPU throttling, and cross-zone network latency.",
            ),
            (
                "Evidence",
                "Collect p50, p95, and p99 latency, request rate, result limit, vector dimension, index type, metric type, filter expression, collection size, loaded replica count, and resource group assignment.",
            ),
            (
                "Isolation",
                "Compare a query without scalar filters, a query with lower top-k, a warm collection after load, and a single-tenant resource group to isolate whether the bottleneck is retrieval, filtering, loading, or resource contention.",
            ),
            (
                "RAG warning",
                "In RAG systems, Milvus retrieval latency and LLM answer latency should be measured separately. A slow generated answer does not necessarily mean vector search is slow.",
            ),
        ],
    },
])


DOCS.extend([
    {
        "doc_id": "milvus_visual_cluster_architecture",
        "title": "Milvus Cluster Architecture Visual Runbook",
        "source_url": "https://milvus.io/docs/architecture_overview.md",
        "visual_kind": "cluster_architecture",
        "metadata": {
            "product": "Milvus",
            "component": "architecture",
            "document_type": "visual",
            "product_version": "latest",
            "source": "curated_visual_poc",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This visual runbook provides a page-level architecture diagram for Milvus cluster support questions. The diagram page is intentionally structured for visual retrieval evaluation.",
            ),
            (
                "Diagram reading guide",
                "Client traffic enters through Milvus Proxy on port 19530. Proxy coordinates with RootCoord, QueryCoord, DataCoord, and IndexCoord. QueryNode serves search, DataNode handles ingestion and flush, IndexNode builds vector indexes, etcd stores metadata, MinIO or S3 stores objects, and Pulsar or Kafka carries message streams.",
            ),
            (
                "Visual question targets",
                "The architecture page is designed to answer visual questions about request flow, proxy, coordinators, query nodes, data nodes, index nodes, etcd, object storage, and message queue dependencies.",
            ),
        ],
    },
    {
        "doc_id": "milvus_visual_monitoring_dashboard",
        "title": "Milvus Monitoring Dashboard Visual Runbook",
        "source_url": "https://milvus.io/docs/monitor.md",
        "visual_kind": "monitoring_dashboard",
        "metadata": {
            "product": "Milvus",
            "component": "observability",
            "document_type": "visual",
            "product_version": "latest",
            "source": "curated_visual_poc",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This visual runbook simulates a compact monitoring dashboard for Milvus incident triage. It is not a real Grafana export, but it mirrors the evidence a support engineer expects in a ticket.",
            ),
            (
                "Dashboard reading guide",
                "The dashboard highlights p99 latency, error rate, query node memory, object storage errors, compaction backlog, and sealed segment count. Red status means immediate investigation, amber status means watch or correlate with workload changes, and green status means normal.",
            ),
            (
                "Visual question targets",
                "The dashboard page is designed to answer questions about abnormal p99 latency, object storage errors, compaction backlog, high query node memory, and which panel is marked red.",
            ),
        ],
    },
    {
        "doc_id": "milvus_visual_k8s_pod_status",
        "title": "Milvus Kubernetes Pod Status Visual Runbook",
        "source_url": "https://milvus.io/docs/install_cluster-helm.md",
        "visual_kind": "k8s_pod_status",
        "metadata": {
            "product": "Milvus",
            "component": "cluster",
            "document_type": "visual",
            "product_version": "latest",
            "source": "curated_visual_poc",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This visual runbook simulates kubectl get pods output for a Milvus cluster support ticket. The table page contains status, restart count, age, and support action columns.",
            ),
            (
                "Table reading guide",
                "Most Milvus pods are Running, but the querynode-1 row is CrashLoopBackOff with restart count 7. The minio-0 row is Pending and should be checked for PVC and storage class problems.",
            ),
            (
                "Visual question targets",
                "The status table is designed to answer visual questions about which pod is CrashLoopBackOff, which pod is Pending, which component has the most restarts, and which action a support engineer should take.",
            ),
        ],
    },
    {
        "doc_id": "milvus_visual_ports_components_table",
        "title": "Milvus Ports and Components Visual Reference",
        "source_url": "https://milvus.io/docs/install_standalone-docker-compose.md",
        "visual_kind": "ports_components",
        "metadata": {
            "product": "Milvus",
            "component": "networking",
            "document_type": "visual",
            "product_version": "latest",
            "source": "curated_visual_poc",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This visual reference provides a table of Milvus ports, services, and support notes. It is designed for exact visual lookup questions that often appear in deployment support.",
            ),
            (
                "Table reading guide",
                "Port 19530 maps to Milvus gRPC through proxy or standalone. Port 9091 maps to the WebUI. Port 2379 maps to etcd client access. Port 9000 maps to MinIO S3 API, and port 9001 maps to MinIO console.",
            ),
            (
                "Visual question targets",
                "The visual table is designed to answer questions about which service uses 19530, which port exposes WebUI, which MinIO port is for S3 API, and which dependency uses 2379.",
            ),
        ],
    },
    {
        "doc_id": "milvus_visual_incident_flowchart",
        "title": "Milvus Incident Triage Flowchart",
        "source_url": "https://milvus.io/docs/troubleshooting.md",
        "visual_kind": "incident_flowchart",
        "metadata": {
            "product": "Milvus",
            "component": "troubleshooting",
            "document_type": "visual",
            "product_version": "latest",
            "source": "curated_visual_poc",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This visual runbook provides a decision flow for Milvus incident triage. It is designed to test whether the RAG system can retrieve and cite a visual flowchart page.",
            ),
            (
                "Flowchart reading guide",
                "The flow starts with a user report, then checks service reachability, pod or container health, etcd health, object storage health, collection load state, and finally search quality. If service is unreachable, the next visual step is to check proxy service and port 19530.",
            ),
            (
                "Visual question targets",
                "The flowchart page is designed to answer questions about the next step after an unreachable endpoint, after etcd is unhealthy, after object storage errors, and after loaded collections still produce poor results.",
            ),
        ],
    },
    {
        "doc_id": "milvus_visual_backup_restore_flow",
        "title": "Milvus Backup Restore Visual Flow",
        "source_url": "https://milvus.io/docs/milvus_backup_overview.md",
        "visual_kind": "backup_restore_flow",
        "metadata": {
            "product": "Milvus",
            "component": "backup",
            "document_type": "visual",
            "product_version": "latest",
            "source": "curated_visual_poc",
            "permission_group": "tech_support",
            "effective_status": "active",
        },
        "sections": [
            (
                "Purpose",
                "This visual runbook summarizes a safe Milvus backup and restore flow. It is intended for support questions where the answer depends on the order of operational steps.",
            ),
            (
                "Flow reading guide",
                "The flow begins by freezing change risk, recording version and values.yaml, checking object storage credentials, running backup, verifying backup manifest, restoring to a staging cluster, validating row count and search, and only then approving production restore.",
            ),
            (
                "Visual question targets",
                "The flow page is designed to answer questions about which step comes before restore, what must be validated in staging, and why object storage credentials are checked before backup.",
            ),
        ],
    },
])


def main() -> None:
    args = parse_args()
    build_dataset(Path(args.output_dir))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build curated Milvus POC support documents as Markdown and PDF.")
    parser.add_argument("--output-dir", default="data/milvus_poc")
    return parser.parse_args()


def build_dataset(output_dir: Path) -> dict:
    source_dir = output_dir / "source_docs"
    pdf_dir = output_dir / "pdfs"
    source_dir.mkdir(parents=True, exist_ok=True)
    pdf_dir.mkdir(parents=True, exist_ok=True)

    manifest = []
    for doc in DOCS:
        markdown_path = source_dir / f"{doc['doc_id']}.md"
        pdf_path = pdf_dir / f"{doc['doc_id']}.pdf"
        markdown_path.write_text(render_markdown(doc), encoding="utf-8")
        render_pdf(doc, pdf_path)
        manifest.append({
            "doc_id": doc["doc_id"],
            "title": doc["title"],
            "source_url": doc["source_url"],
            "markdown_path": str(markdown_path),
            "pdf_path": str(pdf_path),
            "metadata": doc["metadata"],
        })

    manifest_path = output_dir / "manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "output_dir": str(output_dir),
        "manifest_path": str(manifest_path),
        "doc_count": len(manifest),
    }


def render_markdown(doc: dict) -> str:
    metadata_lines = "\n".join(f"- {key}: {value}" for key, value in doc["metadata"].items())
    sections = "\n\n".join(
        f"## {heading}\n\n{body}"
        for heading, body in doc["sections"]
    )
    return dedent(
        f"""
        # {doc['title']}

        Source: {doc['source_url']}

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        {metadata_lines}

        {sections}
        """
    ).strip() + "\n"


class VisualRunbookPage(Flowable):
    def __init__(self, kind: str, title: str):
        super().__init__()
        self.kind = kind
        self.title = title
        self.width = 500
        self.height = 680

    def wrap(self, avail_width, avail_height):
        self.width = min(avail_width, 500)
        self.height = min(avail_height, 680)
        return self.width, self.height

    def draw(self):
        canvas = self.canv
        canvas.saveState()
        canvas.setFont("Helvetica-Bold", 18)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawString(0, self.height - 24, self.title)
        canvas.setFont("Helvetica", 9)
        canvas.setFillColor(colors.HexColor("#4b5563"))
        canvas.drawString(0, self.height - 42, "Visual evidence page for DocuMind-MM multimodal retrieval evaluation.")
        canvas.setStrokeColor(colors.HexColor("#d1d5db"))
        canvas.line(0, self.height - 54, self.width, self.height - 54)
        if self.kind == "cluster_architecture":
            self._draw_cluster_architecture(canvas)
        elif self.kind == "monitoring_dashboard":
            self._draw_monitoring_dashboard(canvas)
        elif self.kind == "k8s_pod_status":
            self._draw_k8s_pod_status(canvas)
        elif self.kind == "ports_components":
            self._draw_ports_components(canvas)
        elif self.kind == "incident_flowchart":
            self._draw_incident_flowchart(canvas)
        elif self.kind == "backup_restore_flow":
            self._draw_backup_restore_flow(canvas)
        canvas.restoreState()

    def _box(self, canvas, x, y, w, h, label, fill="#f8fafc", stroke="#64748b", font_size=9):
        canvas.setFillColor(colors.HexColor(fill))
        canvas.setStrokeColor(colors.HexColor(stroke))
        canvas.roundRect(x, y, w, h, 6, fill=1, stroke=1)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.setFont("Helvetica-Bold", font_size)
        lines = str(label).split("\n")
        line_y = y + h / 2 + (len(lines) - 1) * 5
        for line in lines:
            text_width = canvas.stringWidth(line, "Helvetica-Bold", font_size)
            canvas.drawString(x + (w - text_width) / 2, line_y, line)
            line_y -= 11

    def _arrow(self, canvas, x1, y1, x2, y2, label=""):
        canvas.setStrokeColor(colors.HexColor("#475569"))
        canvas.setLineWidth(1.2)
        canvas.line(x1, y1, x2, y2)
        dx = 6 if x2 >= x1 else -6
        canvas.line(x2, y2, x2 - dx, y2 + 4)
        canvas.line(x2, y2, x2 - dx, y2 - 4)
        if label:
            canvas.setFont("Helvetica", 7)
            canvas.setFillColor(colors.HexColor("#334155"))
            canvas.drawString((x1 + x2) / 2 - 20, (y1 + y2) / 2 + 5, label)

    def _draw_table(self, canvas, x, y, widths, row_height, rows, header_fill="#e0f2fe"):
        total_width = sum(widths)
        for row_index, row in enumerate(rows):
            cy = y - row_index * row_height
            fill = header_fill if row_index == 0 else ("#ffffff" if row_index % 2 else "#f8fafc")
            canvas.setFillColor(colors.HexColor(fill))
            canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
            canvas.rect(x, cy - row_height, total_width, row_height, fill=1, stroke=1)
            cx = x
            for col_index, value in enumerate(row):
                canvas.setStrokeColor(colors.HexColor("#cbd5e1"))
                canvas.line(cx, cy, cx, cy - row_height)
                canvas.setFillColor(colors.HexColor("#111827"))
                canvas.setFont("Helvetica-Bold" if row_index == 0 else "Helvetica", 8)
                canvas.drawString(cx + 4, cy - row_height + 8, str(value))
                cx += widths[col_index]
            canvas.line(x + total_width, cy, x + total_width, cy - row_height)

    def _draw_cluster_architecture(self, canvas):
        top = self.height - 100
        self._box(canvas, 20, top, 90, 42, "SDK Client\nApps", "#e0f2fe")
        self._box(canvas, 150, top, 120, 42, "Milvus Proxy\nport 19530", "#dcfce7")
        self._box(canvas, 320, top, 120, 42, "Coordinators\nRoot/Query/Data/Index", "#fef3c7")
        self._arrow(canvas, 110, top + 21, 150, top + 21, "gRPC")
        self._arrow(canvas, 270, top + 21, 320, top + 21, "schedule")

        row_y = top - 105
        self._box(canvas, 35, row_y, 105, 48, "QueryNode\nsearch/query", "#f0f9ff")
        self._box(canvas, 190, row_y, 105, 48, "DataNode\ningest/flush", "#f0fdf4")
        self._box(canvas, 345, row_y, 105, 48, "IndexNode\nbuild index", "#fff7ed")
        self._arrow(canvas, 210, top, 90, row_y + 48, "load")
        self._arrow(canvas, 220, top, 242, row_y + 54, "flush")
        self._arrow(canvas, 250, top, 397, row_y + 48, "index")

        dep_y = row_y - 120
        self._box(canvas, 20, dep_y, 115, 50, "etcd\nmetadata", "#ede9fe")
        self._box(canvas, 180, dep_y, 115, 50, "MinIO / S3\nobject storage", "#fae8ff")
        self._box(canvas, 340, dep_y, 115, 50, "Pulsar / Kafka\nmessage queue", "#fee2e2")
        self._arrow(canvas, 380, top, 78, dep_y + 50, "")
        self._arrow(canvas, 242, row_y, 238, dep_y + 50, "segments")
        self._arrow(canvas, 242, row_y, 398, dep_y + 50, "streams")

        canvas.setFont("Helvetica-Bold", 10)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawString(20, dep_y - 34, "Visual answer anchors:")
        canvas.setFont("Helvetica", 9)
        canvas.drawString(20, dep_y - 50, "client -> proxy -> coordinators -> QueryNode/DataNode/IndexNode -> etcd / MinIO / message queue")

    def _draw_monitoring_dashboard(self, canvas):
        cards = [
            ("p99 Search Latency", "920 ms", "RED", "#fee2e2"),
            ("Error Rate", "0.8%", "AMBER", "#fef3c7"),
            ("QueryNode Memory", "91%", "RED", "#fee2e2"),
            ("Object Storage Errors", "17/min", "RED", "#fee2e2"),
            ("Compaction Backlog", "42 tasks", "AMBER", "#fef3c7"),
            ("Sealed Segments", "18,400", "AMBER", "#fef3c7"),
        ]
        x0, y0 = 18, self.height - 140
        for index, (name, value, status, fill) in enumerate(cards):
            x = x0 + (index % 2) * 235
            y = y0 - (index // 2) * 95
            self._box(canvas, x, y, 205, 70, "", fill)
            canvas.setFont("Helvetica-Bold", 10)
            canvas.setFillColor(colors.HexColor("#111827"))
            canvas.drawString(x + 12, y + 48, name)
            canvas.setFont("Helvetica-Bold", 18)
            canvas.drawString(x + 12, y + 22, value)
            canvas.setFont("Helvetica-Bold", 9)
            canvas.setFillColor(colors.HexColor("#991b1b" if status == "RED" else "#92400e"))
            canvas.drawRightString(x + 190, y + 24, status)

        chart_x, chart_y = 35, self.height - 520
        canvas.setFont("Helvetica-Bold", 11)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawString(chart_x, chart_y + 112, "Latency trend: p99 line crosses red threshold after 14:20")
        canvas.setStrokeColor(colors.HexColor("#94a3b8"))
        canvas.rect(chart_x, chart_y, 410, 100, fill=0, stroke=1)
        canvas.setStrokeColor(colors.HexColor("#ef4444"))
        canvas.line(chart_x + 10, chart_y + 70, chart_x + 400, chart_y + 70)
        canvas.setStrokeColor(colors.HexColor("#2563eb"))
        points = [(20, 20), (90, 28), (160, 35), (230, 74), (300, 82), (380, 88)]
        for start, end in zip(points, points[1:]):
            canvas.line(chart_x + start[0], chart_y + start[1], chart_x + end[0], chart_y + end[1])
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#334155"))
        canvas.drawString(chart_x + 270, chart_y + 76, "red threshold")

    def _draw_k8s_pod_status(self, canvas):
        rows = [
            ("Pod", "Ready", "Status", "Restarts", "Support action"),
            ("milvus-proxy-0", "1/1", "Running", "0", "Check service 19530"),
            ("milvus-querynode-0", "1/1", "Running", "1", "Watch memory"),
            ("milvus-querynode-1", "0/1", "CrashLoopBackOff", "7", "Check logs/OOM"),
            ("milvus-datanode-0", "1/1", "Running", "0", "Normal"),
            ("milvus-indexnode-0", "1/1", "Running", "0", "Normal"),
            ("etcd-0", "1/1", "Running", "0", "Check quorum"),
            ("minio-0", "0/1", "Pending", "0", "Check PVC/storage class"),
        ]
        self._draw_table(canvas, 10, self.height - 105, [115, 55, 105, 55, 165], 32, rows)
        canvas.setFont("Helvetica-Bold", 11)
        canvas.setFillColor(colors.HexColor("#991b1b"))
        canvas.drawString(12, self.height - 400, "Visual incident focus: querynode-1 is CrashLoopBackOff with 7 restarts; minio-0 is Pending.")

    def _draw_ports_components(self, canvas):
        rows = [
            ("Port", "Service", "Component", "Support note"),
            ("19530", "Milvus gRPC", "Proxy / Standalone", "Client SDK endpoint"),
            ("9091", "Milvus WebUI", "Standalone", "Admin UI in local deployment"),
            ("2379", "etcd client", "etcd", "Metadata and coordination"),
            ("9000", "S3 API", "MinIO", "Object storage API"),
            ("9001", "Console", "MinIO", "Object storage console"),
            ("9090", "Metrics", "Milvus components", "Prometheus scrape target"),
        ]
        self._draw_table(canvas, 20, self.height - 110, [65, 110, 115, 195], 40, rows)
        canvas.setFont("Helvetica-Bold", 11)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawString(20, self.height - 390, "Visual lookup anchors: 19530 = Milvus gRPC, 9091 = WebUI, 2379 = etcd, 9000 = MinIO S3 API.")

    def _draw_incident_flowchart(self, canvas):
        x = 165
        y = self.height - 110
        nodes = [
            ("User reports\nMilvus unavailable", "#e0f2fe"),
            ("Check proxy service\nand port 19530", "#dcfce7"),
            ("Check pod/container\nhealth", "#fef3c7"),
            ("Check etcd\nmetadata health", "#ede9fe"),
            ("Check MinIO/S3\nobject storage", "#fae8ff"),
            ("Check collection\nload state", "#fff7ed"),
            ("Check search quality\nembedding/filter/metric", "#fee2e2"),
        ]
        previous_y = None
        for index, (label, fill) in enumerate(nodes):
            cy = y - index * 72
            self._box(canvas, x, cy, 170, 42, label, fill)
            if previous_y is not None:
                self._arrow(canvas, x + 85, previous_y, x + 85, cy + 42, "next")
            previous_y = cy
        canvas.setFont("Helvetica-Bold", 10)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawString(20, 72, "Decision anchors: unreachable endpoint -> proxy/19530; etcd unhealthy -> metadata; storage errors -> MinIO/S3.")

    def _draw_backup_restore_flow(self, canvas):
        steps = [
            ("1 Freeze change risk", "pause risky writes"),
            ("2 Record versions", "Milvus, chart, values.yaml"),
            ("3 Check storage credentials", "S3/MinIO access"),
            ("4 Run backup", "metadata + segment files"),
            ("5 Verify manifest", "backup completeness"),
            ("6 Restore to staging", "do not start in production"),
            ("7 Validate data", "row count + search"),
            ("8 Approve production restore", "controlled window"),
        ]
        x_positions = [20, 265]
        y = self.height - 120
        for index, (title, subtitle) in enumerate(steps):
            x = x_positions[index % 2]
            cy = y - (index // 2) * 105
            self._box(canvas, x, cy, 205, 58, f"{title}\n{subtitle}", "#f8fafc")
            if index > 0:
                px = x_positions[(index - 1) % 2] + 205
                py = y - ((index - 1) // 2) * 105 + 29
                tx = x
                ty = cy + 29
                if index % 2 == 1:
                    self._arrow(canvas, px, py, tx, ty, "then")
                else:
                    self._arrow(canvas, x_positions[1] + 102, py - 29, x_positions[1] + 102, ty + 29, "then")
        canvas.setFont("Helvetica-Bold", 10)
        canvas.setFillColor(colors.HexColor("#111827"))
        canvas.drawString(20, 92, "Visual order anchors: credentials before backup; staging restore before production restore; validate row count and search.")


def render_pdf(doc: dict, pdf_path: Path) -> None:
    styles = getSampleStyleSheet()
    story = []
    story.append(Paragraph(doc["title"], styles["Title"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(f"Source: {doc['source_url']}", styles["Normal"]))
    story.append(Spacer(1, 12))
    story.append(Paragraph(
        "Curated support document for the DocuMind-MM Milvus RAG POC. "
        "Content is rewritten from official documentation notes and keeps key support terms.",
        styles["Italic"],
    ))
    story.append(Spacer(1, 12))
    story.append(Paragraph("Metadata", styles["Heading2"]))
    for key, value in doc["metadata"].items():
        story.append(Paragraph(f"{key}: {value}", styles["Normal"]))
    story.append(Spacer(1, 12))

    for index, (heading, body) in enumerate(doc["sections"]):
        if index and index % 4 == 0:
            story.append(PageBreak())
        story.append(Paragraph(heading, styles["Heading2"]))
        if "\n" in body:
            story.append(Preformatted(body, styles["Code"]))
        else:
            story.append(Paragraph(body, styles["BodyText"]))
        story.append(Spacer(1, 10))

    if doc.get("visual_kind"):
        story.append(PageBreak())
        story.append(VisualRunbookPage(doc["visual_kind"], doc["title"]))

    pdf = SimpleDocTemplate(
        str(pdf_path),
        pagesize=A4,
        rightMargin=48,
        leftMargin=48,
        topMargin=48,
        bottomMargin=48,
    )
    pdf.build(story)


if __name__ == "__main__":
    main()
