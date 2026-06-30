# Milvus Cluster Deployment with Helm

        Source: https://milvus.io/docs/install_cluster-helm.md

        Note: This is a curated, rewritten support document for the DocuMind-MM Milvus RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

        ## Metadata

        - product: Milvus
- component: cluster
- document_type: deployment
- product_version: latest
- source: official_docs
- permission_group: tech_support
- effective_status: active

        ## Purpose

This support note summarizes the checks a technical support engineer should perform for a Milvus cluster deployed on Kubernetes with Helm. It is rewritten for the DocuMind-MM POC dataset and keeps the operational terms needed for retrieval evaluation.

## Deployment flow

The common flow is to add the Milvus Helm repository, update chart metadata, prepare a values.yaml file, and run helm install against a Kubernetes namespace. The values file controls replicas, dependencies, storage classes, service exposure, and resource limits.

## Core pods

A cluster deployment commonly contains proxy, rootcoord, querycoord, querynode, indexcoord, indexnode, datacoord, datanode, and streaming or message queue related services. Support engineers should compare expected pods with kubectl get pods before checking application code.

## External dependencies

Milvus cluster mode depends on metadata storage, object storage, and a message queue. In many private deployments these dependencies are etcd, MinIO or S3 compatible storage, and Pulsar, Kafka, or Woodpecker depending on the selected architecture and version.

## Service exposure

Client traffic reaches Milvus through the proxy service. For connection issues, check the Kubernetes service type, load balancer status, node port mapping, DNS name, firewall rules, and whether port 19530 is reachable from the client network.

## Acceptance checks

A deployment is not considered ready until pods are Running, the proxy endpoint is reachable, the health check succeeds, object storage credentials are valid, etcd is healthy, and basic create collection plus search smoke tests can run successfully.
