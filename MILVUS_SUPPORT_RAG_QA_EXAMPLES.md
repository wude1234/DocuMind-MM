# Milvus 技术支持 RAG 典型问答案例

说明：当前环境未启动 Ollama，因此答案层展示为系统降级结果：直接返回检索证据和定位引用。这个状态可用于验证 retrieval、metadata filter、evidence、citation 链路；启动 Ollama 后可重新生成自然语言答案。

## 1. 部署类问题

问题：

```text
Milvus Docker Compose 启动后应该检查哪些容器处于 running 状态？
```

过滤条件：

```json
{"product": "Milvus", "document_type": "deployment"}
```

命中证据：

```text
doc=milvus_install_standalone_docker_compose
page=1
block=milvus_install_standalone_docker_compose_p1_b1
```

证据摘要：

```text
The expected containers are milvus-standalone, milvus-minio, and milvus-etcd.
A support engineer should use docker compose ps to confirm that these containers are Up or healthy.
```

可讲点：

```text
这个问题依赖容器名和命令，keyword anchor 对 milvus-standalone、minio、etcd、docker compose ps 这类精确术语很重要。
```

## 2. 认证类问题

问题：

```text
Milvus 默认 root 用户密码是什么，token 应该怎么写？
```

过滤条件：

```json
{"product": "Milvus", "document_type": "security"}
```

命中证据：

```text
doc=milvus_authenticate
page=1
block=milvus_authenticate_p1_b1
```

证据摘要：

```text
The default root credential used in many Milvus examples is root:Milvus.
When authentication is enabled, clients usually pass a token in the username:password format.
```

可讲点：

```text
账号、密码、token 写法不能由模型编造，必须来自 evidence。
```

## 3. 搜索类问题

问题：

```text
Milvus hybrid search 和 basic vector search 的区别是什么？
```

过滤条件：

```json
{"product": "Milvus", "document_type": "search"}
```

命中证据：

```text
doc=milvus_hybrid_search
page=1
block=milvus_hybrid_search_p1_b0

doc=milvus_single_vector_search
page=1
block=milvus_single_vector_search_p1_b0
```

证据摘要：

```text
Basic vector search usually searches one vector field with one query vector.
Hybrid search handles multiple retrieval requests and fuses or reranks their candidates.
```

可讲点：

```text
这是跨文档比较类问题，需要同时召回 basic search 和 hybrid search 文档。
```

## 4. 故障排查类问题

问题：

```text
etcd 异常可能会影响 Milvus 的哪些能力？
```

过滤条件：

```json
{"product": "Milvus", "document_type": "troubleshooting"}
```

命中证据：

```text
doc=milvus_troubleshooting
page=1
block=milvus_troubleshooting_p1_b1
```

证据摘要：

```text
If etcd is unavailable, Milvus may fail to read or update metadata,
and service startup or coordination may fail.
```

可讲点：

```text
故障排查问题需要把组件名 etcd 和影响范围 metadata、startup、coordination 关联起来。
```

## 5. 索引类问题

问题：

```text
index_type 和 metric_type 分别描述什么？
```

过滤条件：

```json
{"product": "Milvus", "document_type": "index"}
```

命中证据：

```text
doc=milvus_index_vector_fields
page=1
block=milvus_index_vector_fields_p1_b1
```

证据摘要：

```text
The index_type describes the indexing algorithm or structure.
The metric_type describes how vector distance or similarity is calculated.
```

可讲点：

```text
配置项解释类问题需要保留英文原词，避免把 index_type、metric_type 翻译后丢失准确性。
```

## 6. 当前运行命令

示例查询使用：

```bash
EMBEDDING_BACKEND=bge \
EMBEDDING_PROVIDER=hf \
EMBEDDING_MODEL_NAME=/home/zrr/models/bge-small-zh-v1.5 \
EMBEDDING_DEVICES=cpu \
EMBEDDING_USE_FP16=0 \
COLLECTION_NAME=documind_text_milvus_bge_support \
VISUAL_INDEX_BACKEND=mock \
PARSER_BACKEND=simple \
/home/zrr/anaconda3/envs/documind_mm/bin/python - <<'PY'
from src.schema import DocumentMetadata
from src.service import DocuMindService

service = DocuMindService()
result = service.query(
    question="index_type 和 metric_type 分别描述什么？",
    top_k=3,
    mode="hybrid",
    metadata_filter=DocumentMetadata(product="Milvus", document_type="index"),
)
print(result.answer)
for evidence in result.evidence:
    print(evidence.doc_id, evidence.page_id, evidence.block_id)
PY
```
