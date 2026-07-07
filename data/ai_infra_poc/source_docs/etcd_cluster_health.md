# etcd Cluster Health and Member Status

Source: https://etcd.io/docs/

Note: This is a curated, rewritten support document for the DocuMind-MM AI infrastructure RAG POC. It preserves key technical terms needed for retrieval evaluation and links back to the official source.

## Metadata

- product: etcd
- component: cluster
- document_type: visual
- product_version: latest
- source: official_docs_curated
- permission_group: ai_infra_support
- effective_status: active

## Support Scope

This document supports `etcd health support` in an AI infrastructure private-deployment environment. It is intended for technical support, delivery engineers, and SRE teams who need evidence-grounded answers from deployment, operations, security, observability, and troubleshooting material.

## Typical Symptoms

- unhealthy member
- leader unavailable

## Triage Checklist

- member list
- endpoint health
- quorum

## Commands and Evidence

- `etcdctl endpoint health`
- `etcdctl member list`
- `etcdctl endpoint status`

## Metrics and Signals

- leader
- raft term

## Escalation Notes

If the first triage pass does not identify the cause, preserve the command output, recent configuration changes, component logs, versions, namespace or cluster name, and exact error message. For private deployment support, never recommend destructive cleanup before verifying backup status and production-data risk.

## Retrieval Anchors

High-value retrieval anchors include `etcd`, `cluster`, `operations`, `member list`, and `etcdctl endpoint health`.

## Visual Evidence Page

The generated PDF contains a second visual evidence page for `architecture`.
It is designed for visual page retrieval questions and includes the following visual anchors:

- leader
- raft term
