# Docker Docker Network and Port Mapping

Source: https://docs.docker.com/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: Docker
- component: network
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `container networking checks` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- port unreachable
- wrong host binding

## Triage Checklist

- published port
- container port
- network alias

## Commands and Evidence

- `docker network inspect`
- `docker port`
- `curl`

## Metrics and Signals

- host port
- container IP

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `Docker`, `network`, `networking`, `published port`, and `docker network inspect`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `ports_table`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- host port
- container IP
