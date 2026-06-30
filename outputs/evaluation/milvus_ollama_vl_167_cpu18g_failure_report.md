# Evaluation Failure Report

## Summary

- `hybrid+ollama_vl167_cpu18g`: cases=167, expected_hit=0.982, answer_hit=0.982, evidence_text_hit=0.976, evidence_page_hit=0.952, visual_page_hit=1.000

## Failure Buckets

### hybrid+ollama_vl167_cpu18g

- `retrieval_miss`: 1
- `page_hit_but_evidence_text_miss`: 2
- `evidence_hit_but_answer_miss`: 0
- `numeric_rewrite_wrong_or_risky`: 0

## Details

### hybrid+ollama_vl167_cpu18g | Pod 状态表中哪个组件需要检查 OOM？

- expected: `milvus-querynode-1|Check logs/OOM`
- expected_pages: `2`
- hits: expected=1 answer=1 evidence_text=1 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`19530|milvus-proxy-0|milvus-querynode-0|milvus-querynode-1|minio-0|CrashLoopBackOff|Pending|Running|metadata|MinIO`
- answer: 简洁答案：querynode-1 需要检查 OOM。\n\n依据：[doc=milvus_visual_k8s_pod_status][page=1] 和 [doc=milvus_visual_k8s_pod_status][page=2]。\n关键术语：19530, milvus-proxy-0, milvus-querynode-0, milvus-querynode-1, minio-0, CrashLoopBackOff, Pending, Running, metadata, MinIO

### hybrid+ollama_vl167_cpu18g | 端口表中 Milvus WebUI 使用哪个端口？

- expected: `9091|Milvus WebUI`
- expected_pages: `2`
- hits: expected=1 answer=1 evidence_text=1 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`19530|2379|9000|9001|metadata|MinIO|S3`
- answer: 简洁答案：端口 9091 用于 Milvus WebUI。\n\n依据：[doc=milvus_visual_ports_components_table][page=1] 和 [E1][page=1][block=milvus_visual_ports_components_table_p1_b0][doc=milvus_visual_ports_components_table][score=0.2500]。\n关键术语：19530, 2379, 9000, 9001, metadata, MinIO, S3

### hybrid+ollama_vl167_cpu18g | 备份恢复流程图中执行 backup 前要检查什么凭证？

- expected: `Check storage credentials|S3|MinIO`
- expected_pages: `2`
- hits: expected=1 answer=1 evidence_text=0 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`Running|values.yaml|object storage|metadata|row count`
- answer: 简洁答案：备份恢复流程图中执行 backup 前要检查存储凭证。\n\n依据：[doc=milvus_visual_backup_restore_flow][page=1] 和 [E1][page=1][block=milvus_visual_backup_restore_flow_p1_b0][doc=milvus_visual_backup_restore_flow][score=0.0607]。\n关键术语：Running, values.yaml, object storage, metadata, row count

### hybrid+ollama_vl167_cpu18g | 架构图顶部中间的绿色框写了哪个端口？

- expected: `Milvus Proxy|port 19530`
- expected_pages: `2`
- hits: expected=0 answer=0 evidence_text=0 evidence_page=1 visual_page=1
- evidence_pages: `2|2|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`object storage|metadata|message queue|Pulsar|Kafka|MinIO|S3|Milvus Proxy|QueryNode|DataNode|IndexNode|RootCoord|QueryCoord|DataCoord|IndexCoord`
- answer: 简洁答案：架构图顶部中间的绿色框写的是端口19530。\n\n依据：[doc=milvus_visual_cluster_architecture][page=2] 和 [E2][page=2][block=milvus_visual_cluster_architecture_p2_b0][doc=milvus_visual_cluster_architecture]。\n关键术语：object storage, metadata, message queue, Pulsar, Kafka, MinIO, S3, Milvus Proxy, QueryNode, DataNode, IndexNode, RootCoord, QueryCoord, DataCoord, IndexCoord

### hybrid+ollama_vl167_cpu18g | 如果只看红色状态，监控页优先提示哪三个风险？

- expected: `p99 Search Latency|QueryNode Memory|Object Storage Errors`
- expected_pages: `2`
- hits: expected=1 answer=1 evidence_text=1 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`object storage|metadata|Object Storage Errors|Compaction Backlog`
- answer: 简洁答案：监控页优先提示 p99 搜索延迟、查询节点内存和对象存储错误这三个风险。\n\n依据：[doc=milvus_visual_monitoring_dashboard][page=1] 和 [E1][page=1][block=milvus_visual_monitoring_dashboard_p1_b0]。\n关键术语：object storage, metadata, Object Storage Errors, Compaction Backlog

### hybrid+ollama_vl167_cpu18g | 端口表中 9000 和 9001 都属于哪个组件？

- expected: `9000|9001|MinIO`
- expected_pages: `2`
- hits: expected=1 answer=1 evidence_text=1 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `2|1`
- validation: `not_numeric_question` missing_terms=`19530|9091|2379|object storage|metadata|S3`
- answer: 简洁答案：端口 9000 和 9001 都属于 MinIO 组件。\n\n依据：[doc=milvus_visual_ports_components_table][page=2] 和 [E1][page=1][block=milvus_visual_ports_components_table_summary_card][doc=milvus_visual_ports_components_table]。\n关键术语：19530, 9091, 2379, object storage, metadata, S3

### hybrid+ollama_vl167_cpu18g | 架构图中 Proxy 下游连接了哪些执行/协调组件？

- expected: `Coordinators|QueryNode|DataNode|IndexNode`
- expected_pages: `2`
- hits: expected=1 answer=1 evidence_text=1 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`19530|object storage|metadata|message queue|Pulsar|Kafka|MinIO|S3|Milvus Proxy|QueryNode|DataNode|IndexNode`
- answer: 简洁答案：Proxy 下游连接了 RootCoord、QueryCoord、DataCoord 和 IndexCoord。\n\n依据：[doc=milvus_visual_cluster_architecture][page=1] 和 [doc=milvus_visual_cluster_architecture][page=2]。\n关键术语：19530, object storage, metadata, message queue, Pulsar, Kafka, MinIO, S3, Milvus Proxy, QueryNode, DataNode, IndexNode

### hybrid+ollama_vl167_cpu18g | 表格底部红色说明把 CrashLoopBackOff 指向哪个组件？

- expected: `querynode-1|CrashLoopBackOff`
- expected_pages: `2`
- hits: expected=0 answer=0 evidence_text=0 evidence_page=1 visual_page=1
- evidence_pages: `2|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`19530|milvus-proxy-0|milvus-querynode-0|milvus-querynode-1|minio-0|etcd-0|Pending|Running|metadata|MinIO|DataNode|IndexNode`
- answer: 简洁答案：表格底部红色说明把 CrashLoopBackOff 指向 querynode-1 组件。\n\n依据：[doc=milvus_visual_k8s_pod_status][page=2] 和 [E4][page=2]。\n关键术语：19530, milvus-proxy-0, milvus-querynode-0, milvus-querynode-1, minio-0, etcd-0, Pending, Running, metadata, MinIO, DataNode, IndexNode

### hybrid+ollama_vl167_cpu18g | Pod 状态表中 Running 但需要关注内存的是哪个 pod？

- expected: `milvus-querynode-0|Running|Watch memory`
- expected_pages: `2`
- hits: expected=0 answer=0 evidence_text=0 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`minio-0|CrashLoopBackOff|Pending|metadata|MinIO`
- answer: 简洁答案：Pod 状态表中 Running 但需要关注内存的是 milvus-querynode-0。\n\n依据：[doc=milvus_visual_k8s_pod_status][page=1] 和 [E1][page=1][block=milvus_visual_k8s_pod_status_p1_b0][doc=milvus_visual_k8s_pod_status]。\n关键术语：minio-0, CrashLoopBackOff, Pending, metadata, MinIO

### hybrid+ollama_vl167_cpu18g | metadata coordination 对应端口表中的哪一行？

- expected: `2379|Metadata and coordination`
- expected_pages: `2`
- hits: expected=1 answer=1 evidence_text=1 evidence_page=0 visual_page=1
- evidence_pages: `1|1|1`
- retrieved_pages: `1|2`
- validation: `not_numeric_question` missing_terms=`19530|9091|9000|9001|MinIO|S3`
- answer: 简洁答案：metadata coordination 对应端口表中的第 3 行。\n\n依据：[doc=milvus_visual_ports_components_table][page=1] 和 [E1][page=1][block=milvus_visual_ports_components_table_p1_b0][doc=milvus_visual_ports_components_table][score=0.0731]，端口 2379 对应 etcd client access，而 etcd 是 metadata and coordination 的组件。\n关键术语：19530, 9091, 9000, 9001, MinIO, S3
