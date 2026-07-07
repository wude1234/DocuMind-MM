# DocuMind-MM

一个分阶段演进的文档 RAG 项目。

当前状态：V1 文本 RAG 已完成，V2 hybrid / remote visual 检索部分完成，V3 轻量评测入口已完成。

- 上传 PDF
- PyMuPDF 抽取文本
- 统一为 `DocumentBlock`
- 建立 Chroma 文本索引
- 提问并返回答案、证据页码、证据文本
- 渲染 PDF 页面图，并在检索块和 evidence 中返回 `image_path`
- 基础 grounding 输出 `highlighted_image_path`
- Ollama 不可用时安全降级
- 支持 `simple` / `mineru` 两种 parser 接口形态
- 支持 `mock` / `bge` 两种 embedding backend
- 支持 `hybrid` 长文档检索：文本 BGE + 远程 Byaldi/ColQwen 页面检索 + page-level context expansion
- 支持可插拔 reranker：`none` / `lexical` / `qwen3`
- 支持 Qwen3 Embedding 实验入口，使用独立 Chroma collection
- 支持异步上传任务：`/upload_async` + `/status/{task_id}`
- 支持文档 registry：`/documents` + `/documents/{doc_id}`
- 支持轻量评测：API eval、CSV 回归评测、V3 Markdown/JSON 指标表
- 支持 Milvus 技术支持 POC：业务元数据过滤、36 份 POC PDF、500 条评测问题（333 条文本、167 条视觉）、视觉型图表/表格 PDF、BGE/mock/reranker 对比
- 支持 AI 基础设施运维支持扩展数据：合并 Milvus、Kubernetes、Helm、Docker、MinIO、etcd、Prometheus/Grafana、vLLM、GPU Operator、Kafka/Pulsar，形成 107 份文档、1058 条评测问题、299 条视觉问题

## 当前范围

已完成：

- `schema` 中间层
- `SimplePDFParser`
- `PageRenderer`
- 可插拔 `EmbeddingModel`
- `ChromaTextIndex`
- `TextRetriever`
- `OllamaClient`
- `FastAPI` 的 `/health` `/upload` `/query`
- `MinerURunner` 与 `MinerUParser`
- 基础 grounding 与高亮图输出
- MinerU 真实 CLI 端到端验收
- Ollama 文本答案生成验收
- 文档 registry、删除文档、重建索引 API
- `hybrid` / `multi-hybrid` 检索、远程 Byaldi/ColQwen 侧车、可插拔 reranker
- 摘要卡片、doc router、表格数值问答增强
- 轻量评测入口与 V3 指标表生成脚本
- Milvus 技术支持 POC：文档元数据、批量生成/索引脚本、direct eval、综合对比结果

未完成：

- 生产级数据仍需继续接入更多真实客户工单、版本化文档和人工标注 bbox
- Qwen-VL 页面图答案默认仍关闭，避免慢查询影响稳定性
- bbox IoU 需要带 bbox 标注的评测集后再正式启用
- VLM 输出仍是 Ollama 自然语言结果，尚未做完整 JSON answer parser / transformers backend

## Milvus 技术支持 POC

基础场景：

```text
面向 Milvus 私有化部署与技术支持场景的企业复杂文档 RAG 系统
```

该 POC 使用 36 份基于 Milvus 官方文档整理的技术支持 PDF，其中包含 6 份视觉型架构图、监控图、Pod 状态表、端口表和流程图 PDF；构造 500 条部署、配置、认证、搜索、故障排查、管理、索引、备份、升级、观测、资源组、配额、数据导入、分区、过滤、一致性、性能和视觉类问题，其中 333 条文本问答、167 条视觉页面问答，验证企业 RAG 中的业务元数据过滤、视觉页面召回、检索证据追溯和评测闭环。

关键文档：

- [数据集说明](MILVUS_DATASET_CARD.md)
- [典型问答案例](MILVUS_SUPPORT_RAG_QA_EXAMPLES.md)
- [AI Infra 扩展数据集说明](AI_INFRA_DATASET_CARD.md)

## AI 基础设施运维支持扩展数据

扩展场景：

```text
面向 AI 基础设施私有化部署、运维排障和售后技术支持的多模态 RAG 系统
```

在 Milvus 技术支持 POC 的基础上，新增 Kubernetes、Helm、Docker、MinIO、etcd、Prometheus、Grafana、vLLM、NVIDIA GPU Operator、Apache Kafka 和 Apache Pulsar 等公开官方文档的整理版支持文档，覆盖容器编排、Helm 发布、对象存储、元数据存储、监控告警、大模型推理服务、GPU 运维和消息队列排障。

当前扩展规模：

```text
Milvus 基础文档：36 份
新增 AI 基础设施文档：71 份
合并文档：107 份
Milvus 基础评测：500 条
新增扩展评测：558 条
合并评测：1058 条
合并视觉评测：299 条
```

生成扩展数据：

```bash
/home/zrr/anaconda3/envs/documind_mm/bin/python scripts/build_ai_infra_poc_data.py
```

主要输出：

```text
data/ai_infra_poc/manifest.json
data/ai_infra_poc/source_docs/
data/ai_infra_poc/pdfs/
eval_cases.ai_infra_extra.jsonl
eval_cases.ai_infra_full.jsonl
eval_cases.ai_infra.visual_extra.jsonl
eval_cases.ai_infra.visual_full.jsonl
AI_INFRA_DATASET_CARD.md
```

索引扩展数据：

```bash
EMBEDDING_BACKEND=bge \
EMBEDDING_PROVIDER=hf \
EMBEDDING_MODEL_NAME=/home/zrr/models/bge-small-zh-v1.5 \
EMBEDDING_DEVICES=cpu \
EMBEDDING_USE_FP16=0 \
COLLECTION_NAME=documind_text_ai_infra_bge_support_v1 \
VISUAL_INDEX_BACKEND=mock \
PARSER_BACKEND=simple \
/home/zrr/anaconda3/envs/documind_mm/bin/python scripts/index_milvus_poc_docs.py \
  --manifest data/ai_infra_poc/manifest.json \
  --parser-backend simple
```

生成并索引 Milvus POC 数据：

```bash
/home/zrr/anaconda3/envs/documind_mm/bin/python scripts/build_milvus_poc_docs.py \
  --output-dir data/milvus_poc

EMBEDDING_BACKEND=bge \
EMBEDDING_PROVIDER=hf \
EMBEDDING_MODEL_NAME=/home/zrr/models/bge-small-zh-v1.5 \
EMBEDDING_DEVICES=cpu \
EMBEDDING_USE_FP16=0 \
COLLECTION_NAME=documind_text_milvus_bge_support_v2 \
VISUAL_INDEX_BACKEND=mock \
PARSER_BACKEND=simple \
/home/zrr/anaconda3/envs/documind_mm/bin/python scripts/index_milvus_poc_docs.py \
  --manifest data/milvus_poc/manifest.json \
  --parser-backend simple
```

运行评测：

```bash
/home/zrr/anaconda3/envs/documind_mm/bin/python scripts/build_milvus_eval_cases.py \
  --output eval_cases.milvus.jsonl

EMBEDDING_BACKEND=bge \
EMBEDDING_PROVIDER=hf \
EMBEDDING_MODEL_NAME=/home/zrr/models/bge-small-zh-v1.5 \
EMBEDDING_DEVICES=cpu \
EMBEDDING_USE_FP16=0 \
COLLECTION_NAME=documind_text_milvus_bge_support_v2 \
VISUAL_INDEX_BACKEND=mock \
PARSER_BACKEND=simple \
/home/zrr/anaconda3/envs/documind_mm/bin/python scripts/evaluate_rag.py \
  --direct \
  --cases eval_cases.milvus.jsonl \
  --modes text-rag hybrid \
  --mode-label-suffix bge \
  --top-k 3 \
  --output outputs/evaluation/milvus_v2_bge_results.csv

/home/zrr/anaconda3/envs/documind_mm/bin/python scripts/compute_v3_metrics.py \
  outputs/evaluation/milvus_v2_results.csv \
  outputs/evaluation/milvus_v2_hybrid_lexical_results.csv \
  outputs/evaluation/milvus_v2_bge_results.csv \
  --output-json outputs/evaluation/milvus_v2_full_comparison_metrics.json \
  --output-md outputs/evaluation/milvus_v2_full_comparison_results.md
```

当前综合结果见：

```text
outputs/evaluation/milvus_v2_full_comparison_results.md
```

注意：当前 `answer_hit` 主要受 Ollama 是否启动影响。未启动 Ollama 时，系统会安全降级为返回检索证据和引用；此时重点查看 `Evidence Text Hit`、`Evidence Page Hit`、`Citation Hit` 和 `Latency`。

## 目录

```text
DocuMind-MM/
├── api.py
├── requirements.txt
├── src/
│   ├── schema.py
│   ├── config.py
│   ├── service.py
│   ├── parser/
│   ├── index/
│   ├── retriever/
│   └── vlm/
└── tests/
```

## 运行

```bash
cd /home/zrr/study/work2/DocuMind-MM
conda activate documind_mm
python -m pip install -r requirements.txt
scripts/run_server_conda.sh
```

真实 demo 推荐用固化配置启动：

```bash
# 终端 1：启动 remote Byaldi/ColQwen 视觉检索侧车
VISUAL_INDEX_MODEL_NAME=/home/zrr/models/colqwen2-v1.0-local \
VISUAL_INDEX_ROOT=$PWD/indexes/byaldi_remote \
BYALDI_PORT=8011 \
scripts/run_byaldi_sidecar_local.sh

# 终端 2：启动 DocuMind-MM 主服务
scripts/run_real_demo.sh
```

`scripts/run_real_demo.sh` 默认使用 MinerU + BGE + remote Byaldi + lexical reranker。切 Qwen3 embedding / reranker 或 VLM：

```bash
EMBEDDING_MODEL_NAME=/home/zrr/models/Qwen3-Embedding-0.6B \
RERANKER_BACKEND=qwen3 \
ENABLE_VLM_ANSWER=1 \
scripts/run_real_demo.sh
```

## 接口

- `GET /health`
- `POST /upload`
- `POST /upload_async`
- `GET /status/{task_id}`
- `GET /documents`
- `GET /documents/{doc_id}`
- `POST /query`

### 上传时切换 parser

默认使用 `simple`：

```bash
curl -X POST "http://127.0.0.1:8001/upload" \
  -F "file=@/path/to/demo.pdf" \
  -F "doc_id=demo"
```

切换到 `mineru`：

```bash
curl -X POST "http://127.0.0.1:8001/upload" \
  -F "file=@/path/to/demo.pdf" \
  -F "doc_id=demo" \
  -F "parser_backend=mineru"
```

## 说明

- 当前默认使用 `MockEmbeddingModel`，保证系统在没有真实 embedding 模型时也能跑通。
- 如果设置 `EMBEDDING_BACKEND=bge`，系统默认用 HuggingFace `AutoModel` 加载 BGE，并支持用 `EMBEDDING_MODEL_NAME`、`EMBEDDING_BATCH_SIZE`、`EMBEDDING_USE_FP16`、`EMBEDDING_DEVICES`、`EMBEDDING_PROVIDER` 调整行为。
- BGE 模式默认使用独立 collection：`documind_text_bge`，避免和 mock embedding 的 64 维索引冲突。
- 如果切到 Qwen3 Embedding，需要设置 `EMBEDDING_POOLING=last`，默认 collection 会变成 `documind_text_qwen3`，必须重新上传或重建文档索引。
- `RERANKER_BACKEND=qwen3` 会在初检候选上做后排，不改变底层 Chroma 索引；没有本地 reranker 模型时先用 `RERANKER_BACKEND=lexical` 验证链路。
- 如果本机 Ollama 可用，会默认用 `qwen2.5:7b` 基于检索上下文生成答案。
- `RENDER_PAGE_IMAGES=1` 时会把 PDF 页面渲染到 `data/page_images/`，为后续 VLM/高亮做准备。
- `VISUALIZATIONS_DIR` 控制 grounding 高亮图输出目录，默认 `outputs/visualizations/`。
- 这版重点是 V1 文本 RAG、结构化证据和后续多模态扩展入口。
- `mineru` 模式要求本机已有 `mineru` CLI 可调用，并能在上传时生成结构化输出。
- V2 已提供 `hybrid` 查询模式骨架，默认 `VISUAL_INDEX_BACKEND=mock`，后续可替换为 Byaldi/ColPali。

### MinerU 真实运行需要什么

如果你要把 `parser_backend=mineru` 真正跑起来，本机还需要额外准备：

- 安装 MinerU：推荐 `uv pip install -U "mineru[all]"`，如果只跑当前项目的 `pipeline` 路径，`mineru[core]` 也够用。
- 下载 MinerU 模型：按当前 MinerU 版本的官方命令下载模型；如果安装后没有 `mineru-models-download`，直接先运行一次 `uv run mineru -p /path/to/demo.pdf -o /tmp/mineru_out -b pipeline` 也会触发本地服务和模型检查。
- 选择模型源：默认是 `HuggingFace`，如果网络受限可以设置 `MINERU_MODEL_SOURCE=modelscope`。
- 确认可执行文件：如果 `mineru` 不在 `PATH`，设置 `MINERU_EXECUTABLE=/path/to/mineru`。
- 当前项目默认走 `-b pipeline`，这条路不需要 `vllm` / `lmdeploy`；只有你后面切到 VLM backend 才需要额外模块。

最小验证命令：

```bash
export MINERU_MODEL_SOURCE=modelscope   # 需要时再开
conda run -n documind_mm mineru -p /path/to/demo.pdf -o /tmp/mineru_out -b pipeline
```

### BGE 真实检索验证

默认 `mock` embedding 只用于跑通链路，检索分数和排序不代表真实语义能力。切到 BGE 后需要重新上传文档重建索引：

```bash
export EMBEDDING_BACKEND=bge
export EMBEDDING_PROVIDER=hf
export EMBEDDING_MODEL_NAME=BAAI/bge-small-zh-v1.5
export EMBEDDING_USE_FP16=0
export EMBEDDING_DEVICES=cpu
export COLLECTION_NAME=documind_text_bge

scripts/run_bge_smoke_conda.sh
```

如果你显式设置 `EMBEDDING_PROVIDER=flagembedding`，需要保证 `FlagEmbedding` 及其 `torch/torchvision/transformers/peft` 依赖版本匹配；否则优先使用默认的 `hf` provider。

如果要用 GPU，在真实终端执行：

```bash
EMBEDDING_DEVICES=cuda:0 EMBEDDING_USE_FP16=1 scripts/run_bge_smoke_conda.sh
```

当前推荐环境是 `conda env: documind_mm`，其中 torch/torchvision 应保持 CUDA 12.4 匹配本机 NVIDIA driver。Codex 工具进程可能没有 `/dev/nvidia*` 访问权限，GPU 验收以你的真实 shell 为准。

服务模式下也要带同样的环境变量启动，然后重新 `/upload` 一次 PDF：

```bash
scripts/run_server_conda.sh
```

### Qwen3 Embedding / Reranker 实验

Qwen3 Embedding 会换索引向量空间，必须重建文档：

```bash
EMBEDDING_MODEL_NAME=/home/zrr/models/Qwen3-Embedding-0.6B \
  scripts/run_qwen3_embedding_smoke.sh

scripts/run_server_qwen3_embedding.sh
```

Qwen3 Reranker 只重排检索候选，可以先不重建索引：

```bash
RERANKER_BACKEND=lexical scripts/run_server_remote_byaldi.sh

# 本地模型下载好后再切真实 reranker
RERANKER_MODEL_NAME=/home/zrr/models/Qwen3-Reranker-0.6B \
  scripts/run_server_qwen3_reranker.sh
```

推荐先做 reranker，因为它不破坏现有 BGE/Byaldi 索引；确认收益后再做 Qwen3 Embedding 对比。

### 后续模型实验顺序

当前稳定主链路建议保持：`BGE/Qwen3 Embedding 二选一` + `Qwen3 Reranker 或 lexical reranker` + `remote Byaldi`。高风险新模型不要直接替换主服务，先用独立端口和独立索引目录 A/B。

1. `ColQwen2.5-v0.2`：作为视觉检索侧车实验，模型目录建议 `/home/zrr/models/colqwen2.5-v0.2-local`，索引目录 `indexes/byaldi_colqwen25`，端口 `8012`。

```bash
VISUAL_INDEX_MODEL_NAME=/home/zrr/models/colqwen2.5-v0.2-local \
VISUAL_INDEX_ROOT=$PWD/indexes/byaldi_colqwen25 \
BYALDI_PORT=8012 \
scripts/run_byaldi_sidecar_colqwen25.sh

VISUAL_INDEX_URL=http://127.0.0.1:8012 \
RERANKER_BACKEND=lexical \
scripts/run_server_remote_byaldi.sh
```

2. `Jina Embeddings v4`：先做离线实验，不进主服务默认链路。它是统一多模态 embedding 路线，依赖和显存压力更高，需要单独环境、单独 collection、单独评测后再判断是否替换视觉侧车。

3. `query rewrite`：默认已开启 `QUERY_REWRITE_BACKEND=rule`，用于把中文问题补充英文检索 hint，例如 `表 1`、`Figure 7`、`GenEval`、`token geometry`，主要改善中英混合论文检索。

### Hybrid 查询

```bash
curl -X POST "http://127.0.0.1:8001/query" \
  -H "Content-Type: application/json" \
  -d '{"doc_id":"demo","question":"这份文档讲了什么？","top_k":3,"mode":"hybrid"}'
```

### 多 PDF 联合问答

如果要在多个已索引文档中联合检索和回答，使用 `mode=multi-hybrid`。不传 `doc_ids` 时，会先用 doc-level router 从全库选择 top-N 文档，再进入现有 hybrid 检索：

```bash
curl -X POST "http://127.0.0.1:8001/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question":"哪篇论文讨论 prompt forgetting？方法是什么？",
    "top_k":5,
    "mode":"multi-hybrid"
  }'
```

也可以显式限制候选文档：

```bash
curl -X POST "http://127.0.0.1:8001/query" \
  -H "Content-Type: application/json" \
  -d '{
    "doc_ids":["paper_a","paper_b"],
    "question":"比较这两个文档的方法和实验结果差异",
    "top_k":5,
    "mode":"multi-hybrid"
  }'
```

多文档查询会先路由候选文档，然后对每个候选文档分别执行现有 `hybrid` 检索，再合并候选证据并统一 rerank。返回的 `evidence`、`retrieved_blocks`、`retrieved_pages` 都会带 `doc_id`，用于区分证据来源。

router 配置：

```bash
export DOC_ROUTER_TOP_N=3
export DOC_ROUTER_DENSE_TOP_K=24
export DOC_ROUTER_KEYWORD_TOP_K=32
export DOC_ROUTER_PROFILE_BLOCK_LIMIT=40
export MULTI_HYBRID_PER_DOC_K=0   # 0 表示按 top_k 自动放大
```

效率优先配置，适合大量 PDF 全库问答的日常交互：

```bash
export DOC_ROUTER_TOP_N=2
export DOC_ROUTER_DENSE_TOP_K=12
export DOC_ROUTER_KEYWORD_TOP_K=16
export DOC_ROUTER_PROFILE_BLOCK_LIMIT=24
export MULTI_HYBRID_PER_DOC_K=4
export RERANKER_CANDIDATE_K=5
export RERANKER_KEEP_K=5
```

准确率优先配置，适合最终评测或复杂表格/图注问题：

```bash
export DOC_ROUTER_TOP_N=4
export DOC_ROUTER_DENSE_TOP_K=32
export DOC_ROUTER_KEYWORD_TOP_K=48
export DOC_ROUTER_PROFILE_BLOCK_LIMIT=64
export MULTI_HYBRID_PER_DOC_K=8
export RERANKER_CANDIDATE_K=12
export RERANKER_KEEP_K=8
```

批量导入 `pdf/` 目录：

```bash
conda run --no-capture-output -n documind_mm python scripts/index_pdf_dir.py \
  --pdf-dir /home/zrr/study/work2/DocuMind-MM/pdf \
  --parser-backend mineru \
  --skip-existing
```

先看 doc_id 映射，不实际解析：

```bash
conda run --no-capture-output -n documind_mm python scripts/index_pdf_dir.py \
  --pdf-dir /home/zrr/study/work2/DocuMind-MM/pdf \
  --dry-run
```

### 异步上传

```bash
curl -X POST "http://127.0.0.1:8001/upload_async" \
  -F "file=@/path/to/demo.pdf" \
  -F "doc_id=demo" \
  -F "parser_backend=mineru"

curl "http://127.0.0.1:8001/status/<task_id>"
```

### 项目化增强能力

引用定位增强：

- `/query` 返回的 `evidence` 会包含 `doc_id`、`page_id`、`block_id`、`pdf_path`、`highlighted_image_path`。
- 答案会追加 `定位引用：[doc=...][page=...][block=...]`，便于追踪证据来源。
- `/ui` 中点击 evidence 的“显示高亮”可打开对应高亮图，“打开PDF”可打开原 PDF。

多 PDF 对比问答：

```bash
curl -X POST "http://127.0.0.1:8001/query" \
  -H "Content-Type: application/json" \
  -d '{
    "question":"比较这几篇论文的方法、数据集、指标、局限",
    "top_k":5,
    "mode":"multi-hybrid"
  }'
```

如果问题包含“比较/对比/差异”，系统会基于文档摘要卡片追加结构化 Markdown 对比表。

文档摘要卡片：

```bash
curl "http://127.0.0.1:8001/documents/<doc_id>/summary"
curl "http://127.0.0.1:8001/documents/<doc_id>/summary?rebuild=true"
```

摘要卡片包含 `title`、`abstract`、`methods`、`datasets`、`experiments`、`limitations`、`keywords`，会被 doc router 和前端使用。

默认摘要为规则抽取，稳定且不依赖 LLM。如果需要更高质量摘要，可在启动服务前开启：

```bash
export ENABLE_LLM_SUMMARY=1
export OLLAMA_CHAT_MODEL=qwen2.5:7b
```

LLM 摘要失败会自动回退到规则摘要。

表格问答增强：

- MinerU 表格 HTML 会被解析成行列结构。
- 支持“最高/最低/相比/提升多少”等表格数值问题。
- 对指定指标列，例如 `GenEval`、`VIEScore`，优先按对应列抽取，不混用其它指标。
- 支持常见 `rowspan` / `colspan`，会先展开为矩阵再做数值抽取。

视觉图表问答：

```bash
export ENABLE_VLM_ANSWER=1
export OLLAMA_VLM_MODEL=qwen2.5vl:7b
```

开启后，`hybrid` 和 `multi-hybrid` 都会在有命中页面图时调用 VLM；适合 Figure、图表趋势、页面视觉内容类问题。默认关闭，避免慢查询影响日常问答。

批量评测面板：

```bash
curl "http://127.0.0.1:8001/eval/questions"
curl -X POST "http://127.0.0.1:8001/eval/run" \
  -H "Content-Type: application/json" \
  -d '{}'
```

评测集默认读取 `data/registry/eval_questions.json`，指标包括 `doc_recall_rate`、`answer_term_rate`、`citation_hit_rate`、`avg_latency_sec`。`/ui` 里也提供“运行评测”按钮。

V3 风格结果表：

```bash
scripts/run_tome_smoke_eval.sh
conda run --no-capture-output -n documind_mm python scripts/compute_v3_metrics.py \
  outputs/evaluation/tome_smoke_latest.csv \
  --output-json outputs/evaluation/v3_metrics.json \
  --output-md outputs/evaluation/v3_results.md
```

`compute_v3_metrics.py` 会汇总 `evaluate_rag.py` 生成的 CSV，输出 Recall@k proxy、Answer Hit、Evidence Hit、Visual Recall@k、Citation Hit 和 latency。`bbox_iou` 已预留字段，等评测样本包含 bbox 标注后启用。

从当前已索引文档自动生成评测集：

```bash
conda run --no-capture-output -n documind_mm python scripts/generate_eval_questions.py \
  --output data/registry/eval_questions.json
```

脚本会基于文档摘要、表格块和 Figure/Fig. 图注生成标题、表格、图注类评测问题。

`/status/{task_id}` 会返回 `status`、`phase` 和 `message`，用于区分排队、解析索引、完成或失败。

### 文档列表

```bash
curl "http://127.0.0.1:8001/documents"
curl "http://127.0.0.1:8001/documents/demo"
```

文档详情会附带真实索引状态，例如 `indexed_block_count`、`indexed_page_count`、`page_image_count_actual`、`index_ready`、`page_images_ready` 和 `needs_rebuild`。

重建已有文档索引：

```bash
curl -X POST "http://127.0.0.1:8001/documents/demo/rebuild"
```

如果 registry 中缺少已有文档，但 Chroma/page images 已存在，可先注册：

```bash
conda run -n documind_mm python scripts/register_existing_doc.py tome_binding_paper
```

### 前端 UI

```text
http://127.0.0.1:8001/ui
```

UI 支持文档选择、text-rag/hybrid 查询、证据块、debug 信息和高亮图展示。

### 运行健康检查

```bash
scripts/doctor_conda.sh --fail-on-unhealthy
```

### 复杂 PDF 回归评测

当前复杂论文评测集：

- `eval_cases.tome.jsonl`

运行：

```bash
scripts/run_tome_eval.sh
```

最新目标线：

- `text-rag expected_hit ~= 0.50`
- `hybrid expected_hit ~= 1.00`
- `hybrid answer_hit ~= 0.60`

### 测试分层

默认 `pytest -q` 只跑快速单元测试，跳过 `slow` 和 `external` marker。慢速端到端测试显式开启：

```bash
pytest -q -m slow
pytest -q -m "slow or external"
```
