# AI Infrastructure Support RAG POC Dataset

This dataset extends the original Milvus support POC into an AI infrastructure private-deployment and operations support scenario.

## Scale

- Base Milvus documents: 36
- Added AI infrastructure documents: 71
- Total manifest documents: 107
- Base Milvus eval cases: 500
- Added eval cases: 558
- Combined eval cases: 1058
- Added visual eval cases: 132
- Combined visual eval cases: 299

## Added Products

- Apache Kafka: 5
- Apache Pulsar: 5
- Docker: 6
- Grafana: 6
- Helm: 6
- Kubernetes: 12
- MinIO: 7
- NVIDIA GPU Operator: 5
- Prometheus: 6
- etcd: 6
- vLLM: 7

## Added Document Types

- configuration: 2
- deployment: 5
- governance: 1
- maintenance: 1
- networking: 1
- observability: 5
- operations: 8
- performance: 1
- security: 7
- serving: 2
- storage: 4
- troubleshooting: 1
- visual: 33

## Business Scenario

The expanded dataset models AI infrastructure private delivery and technical support. It covers vector database support, Kubernetes operations, Helm release management, Docker runtime checks, MinIO object storage, etcd disaster recovery, Prometheus/Grafana observability, vLLM serving, GPU Operator troubleshooting, and Kafka/Pulsar messaging support.

## Generated Files

- `data/ai_infra_poc/manifest.json`
- `data/ai_infra_poc/source_docs/`
- `data/ai_infra_poc/pdfs/`
- `eval_cases.ai_infra_extra.jsonl`
- `eval_cases.ai_infra_full.jsonl`
- `eval_cases.ai_infra.visual_extra.jsonl`
- `eval_cases.ai_infra.visual_full.jsonl`

## Data Policy

The documents are curated and rewritten support notes derived from public official documentation. They are intended for reproducible RAG evaluation and do not contain private company data.
