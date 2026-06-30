# Milvus 技术支持 RAG POC 数据集说明

## 1. 数据集目标

本数据集用于验证 DocuMind-MM 在技术支持场景下的复杂文档 RAG 能力。它模拟 ToB 软件公司交付 Milvus 私有化部署方案后，技术支持工程师需要查询部署、配置、认证、搜索和故障排查文档的日常工作流。

数据集不是海量知识库，而是小规模、高技术密度的 POC：

```text
文档来源：Milvus 官方公开文档
当前文档数：36 篇
当前评测问题数：500 条
文本评测问题数：333 条
视觉文档数：6 篇
视觉评测问题数：167 条
覆盖场景：deployment、configuration、security、search、troubleshooting、administration、index、upgrade、backup、observability、resource_management、quota、ingestion、mutation、partition、filtering、consistency、operations、maintenance、schema、performance、visual
```

## 2. 推荐文档来源

当前数据集整理了以下 Milvus 官方文档主题，并上传时补充业务元数据：

| doc_id | document_type | component | 建议来源 |
|---|---|---|---|
| milvus_install_standalone_docker_compose | deployment | standalone | https://milvus.io/docs/install_standalone-docker-compose.md |
| milvus_configure_docker | configuration | standalone | https://milvus.io/docs/configure-docker.md |
| milvus_troubleshooting | troubleshooting | operations | https://milvus.io/docs/troubleshooting.md |
| milvus_authenticate | security | auth | https://milvus.io/docs/authenticate.md |
| milvus_users_and_roles | security | rbac | https://milvus.io/docs/users_and_roles.md |
| milvus_single_vector_search | search | vector_search | https://milvus.io/docs/single-vector-search.md |
| milvus_hybrid_search | search | hybrid_search | https://milvus.io/docs/hybrid_search_with_milvus.md |
| milvus_manage_databases | administration | database | https://milvus.io/docs/manage_databases.md |
| milvus_manage_collections | administration | collection | https://milvus.io/docs/manage-collections.md |
| milvus_index_vector_fields | index | index | https://milvus.io/docs/index-vector-fields.md |
| milvus_install_cluster_helm | deployment | cluster | https://milvus.io/docs/install_cluster-helm.md |
| milvus_configure_helm_values | configuration | cluster | https://milvus.io/docs/configure-helm.md |
| milvus_upgrade_cluster_helm | upgrade | cluster | https://milvus.io/docs/upgrade_milvus_cluster-helm.md |
| milvus_backup_restore | backup | backup | https://milvus.io/docs/milvus_backup_overview.md |
| milvus_monitoring_alerts | observability | observability | https://milvus.io/docs/monitor.md |
| milvus_resource_groups | resource_management | resource_group | https://milvus.io/docs/manage_resource_group.md |
| milvus_quota_and_limits | quota | quota | https://milvus.io/docs/configure_quota_limits.md |
| milvus_bulk_import | ingestion | data_ingestion | https://milvus.io/docs/import-data.md |
| milvus_insert_upsert_delete | mutation | data_mutation | https://milvus.io/docs/insert-update-delete.md |
| milvus_partitions_partition_key | partition | partition | https://milvus.io/docs/use-partition-key.md |
| milvus_scalar_filtering | filtering | filtering | https://milvus.io/docs/filtered-search.md |
| milvus_consistency_levels | consistency | consistency | https://milvus.io/docs/consistency.md |
| milvus_load_release_replicas | operations | query_node | https://milvus.io/docs/load-and-release.md |
| milvus_compaction | maintenance | maintenance | https://milvus.io/docs/compact-data.md |
| milvus_schema_dynamic_fields | schema | schema | https://milvus.io/docs/schema.md |
| milvus_json_array_fields | schema | schema | https://milvus.io/docs/use-json-fields.md |
| milvus_full_text_search | search | search | https://milvus.io/docs/full-text-search.md |
| milvus_range_search | search | search | https://milvus.io/docs/range-search.md |
| milvus_troubleshoot_search_quality | troubleshooting | search_quality | https://milvus.io/docs/single-vector-search.md |
| milvus_troubleshoot_latency | performance | performance | https://milvus.io/docs/performance_faq.md |
| milvus_visual_cluster_architecture | visual | architecture | https://milvus.io/docs/architecture_overview.md |
| milvus_visual_monitoring_dashboard | visual | observability | https://milvus.io/docs/monitor.md |
| milvus_visual_k8s_pod_status | visual | cluster | https://milvus.io/docs/install_cluster-helm.md |
| milvus_visual_ports_components_table | visual | networking | https://milvus.io/docs/install_standalone-docker-compose.md |
| milvus_visual_incident_flowchart | visual | troubleshooting | https://milvus.io/docs/troubleshooting.md |
| milvus_visual_backup_restore_flow | visual | backup | https://milvus.io/docs/milvus_backup_overview.md |

如果部分链接在 Milvus 版本中发生变化，以官方 docs 搜索结果为准，但文档类型和问题类型保持不变。

## 3. 上传元数据规范

上传每篇文档时建议使用：

```json
{
  "product": "Milvus",
  "component": "standalone",
  "document_type": "deployment",
  "product_version": "latest",
  "source": "official_docs",
  "permission_group": "tech_support",
  "effective_status": "active"
}
```

字段含义：

```text
product
  固定为 Milvus。

component
  文档主题或组件，例如 standalone、auth、hybrid_search、operations。

document_type
  deployment、configuration、security、search、troubleshooting、administration、index、upgrade、backup、observability、resource_management、quota、ingestion、mutation、partition、filtering、consistency、operations、maintenance、schema、performance、visual。

product_version
  POC 阶段可统一使用 latest，后续可扩展 v2.5、v2.6。

source
  固定为 official_docs。

permission_group
  固定为 tech_support。

effective_status
  active 或 deprecated。
```

## 4. 评测样本规范

评测文件：

```text
eval_cases.milvus.jsonl
```

每行一个 JSON 对象，字段如下：

```json
{
  "doc_id": "milvus_install_standalone_docker_compose",
  "question": "Milvus Docker Compose 启动后应该检查哪些容器状态？",
  "category": "deployment",
  "expected_any": ["milvus-standalone", "etcd", "minio"],
  "expected_all": ["docker compose"],
  "expected_doc_type": "deployment",
  "mode": "hybrid"
}
```

字段说明：

```text
doc_id
  期望优先命中的文档。

question
  技术支持工程师可能提出的问题，允许中文问题包含英文术语。

category
  问题类别。

expected_any
  答案或 evidence 中命中任意一个即可。

expected_all
  答案或 evidence 中应同时命中的关键术语。

expected_pages
  可选。PDF 页码固定后再补充。

expected_doc_type
  期望文档类型，用于验证 metadata filter。
```

## 5. 问题类型设计

当前数量：

```text
deployment：25 条
configuration：23 条
security：16 条
search：37 条
troubleshooting：24 条
administration：18 条
index：12 条
schema：20 条
visual：167 条
backup、observability：每类 13 条
upgrade、resource_management、quota、ingestion、mutation、partition、filtering、consistency、operations、maintenance、performance：每类 12 条
```

## 6. 验收标准

阶段 2 完成标准：

```text
1. 本文件存在并说明数据来源和字段。
2. eval_cases.milvus.jsonl 至少包含 500 条评测问题。
3. 每条问题包含 doc_id、question、category、expected_any 或 expected_all。
4. 覆盖 deployment、configuration、security、search、troubleshooting、administration/index。
5. 36 份文档均有对应评测 case，且每条 case 带 expected_pages。
6. 至少 6 份视觉型 PDF 和 167 条视觉问题指向视觉证据页。
```

## 7. 项目说明

这个数据集可以这样解释：

```text
我没有使用公司私有数据，而是基于 Milvus 官方文档构造了一个可复现的技术支持 POC 数据集。它包含 36 份技术支持文档和 500 条评测问题，其中 333 条是文本问答、167 条是视觉页面理解问答；6 份视觉型 PDF 覆盖架构图、监控图、Pod 状态表、端口表和流程图。问题覆盖部署、配置、认证、搜索、故障排查、备份恢复、升级、观测、资源组、配额、数据导入、分区、过滤、一致性、性能和视觉页面理解等 ToB 技术支持场景，并用固定问题集评测 text-rag、hybrid-rag 和 reranker 的证据命中率、答案命中率、视觉页面命中率、引用率和延迟。
```
