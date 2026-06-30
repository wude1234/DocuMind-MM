# DocuMind-MM Conda 环境

推荐使用已有环境：

```bash
conda activate documind_mm
export LD_LIBRARY_PATH="$CONDA_PREFIX/lib:${LD_LIBRARY_PATH:-}"
```

当前项目不再推荐 `.venv + uv run` 作为主运行方式，原因是 `.venv` 里曾出现 `torch 2.11.0+cu130` 与本机 CUDA 12.4 driver 不匹配的问题。

## 安装 / 检查

```bash
cd /home/zrr/study/work2/DocuMind-MM
scripts/install_conda_documind.sh
```

脚本会自动把 conda 环境的 `lib/` 放到 `LD_LIBRARY_PATH` 前面，避免系统 `libstdc++.so.6` 抢先加载导致 `CXXABI_1.3.15 not found`。

## BGE Smoke

CPU 验收：

```bash
scripts/run_bge_smoke_conda.sh
```

GPU 验收：

```bash
EMBEDDING_DEVICES=cuda:0 EMBEDDING_USE_FP16=1 scripts/run_bge_smoke_conda.sh
```

## 启动服务

```bash
scripts/run_server_conda.sh
```

默认配置：

- `PARSER_BACKEND=mineru`
- `EMBEDDING_BACKEND=bge`
- `EMBEDDING_PROVIDER=hf`
- `EMBEDDING_DEVICES=cpu`
- `COLLECTION_NAME=documind_text_bge`
- `VISUAL_INDEX_BACKEND=mock`
- `ENABLE_VLM_ANSWER=0`

`scripts/run_server_conda.sh` 只使用 conda 环境中的 `mineru`。不要混用项目 `.venv/bin/mineru`，因为它会加载 `.venv` 里的 torch/torchvision，可能触发 `operator torchvision::nms does not exist`。

安装 MinerU 到 conda：

```bash
conda run -n documind_mm python -m pip install -U "mineru[all]"
```

如果安装 MinerU/Byaldi 后 torch 或 transformers 被升级，恢复本机 CUDA 12.4 稳定组合：

```bash
python -m pip install --force-reinstall \
  --index-url https://download.pytorch.org/whl/cu124 \
  torch==2.6.0+cu124 torchvision==0.21.0+cu124 torchaudio==2.6.0+cu124

python -m pip install --force-reinstall "transformers==4.57.6" "tokenizers>=0.22,<0.23"
```

如需 GPU：

```bash
EMBEDDING_DEVICES=cuda:0 EMBEDDING_USE_FP16=1 scripts/run_server_conda.sh
```

## V2 真实视觉检索

MinerU 当前稳定依赖 `transformers==4.57.6`，而 `colpali-engine 0.3.16` 依赖 `transformers>=5.3,<6`。不要把 Byaldi/ColPali 装在主环境 `documind_mm` 里长期运行；推荐使用独立 conda 环境作为视觉检索侧车服务。

创建视觉检索环境：

```bash
conda create -y -n documind_byaldi python=3.10
conda activate documind_byaldi
python -m pip install -U pip
python -m pip install byaldi fastapi "uvicorn[standard]" pydantic httpx pillow
```

如果需要固定 CUDA wheel，可在 `documind_byaldi` 中按该环境实际需求安装 PyTorch。这个环境可以使用 `transformers 5.x`，不影响主环境 MinerU。

启动 Byaldi 侧车服务：

```bash
cd /home/zrr/study/work2/DocuMind-MM
BYALDI_ENV_NAME=documind_byaldi scripts/run_byaldi_server_conda.sh
```

主服务启用远程视觉索引：

```bash
conda activate documind_mm
export VISUAL_INDEX_BACKEND=remote
export VISUAL_INDEX_URL=http://127.0.0.1:8011
export ENABLE_VLM_ANSWER=1
export OLLAMA_VLM_MODEL=qwen2.5vl:7b
EMBEDDING_DEVICES=cuda:0 EMBEDDING_USE_FP16=1 scripts/run_server_conda.sh
```

上传时如果返回 `visual_index_count > 0` 且 `visual_index_error=null`，说明真实视觉索引已建立；查询时 `hybrid.visual_topk > 0` 说明视觉检索参与召回。

### 同环境 Byaldi 不推荐

默认 `hybrid` 使用 `mock` 视觉索引，只验证接口闭环。要启用真实 page-image 视觉检索，需要安装 Byaldi/ColPali 依赖并下载模型：

```bash
conda activate documind_mm
python -m pip install byaldi
python -m pip install --force-reinstall "transformers==4.57.6" "tokenizers>=0.22,<0.23"
```

启动时切换后端：

```bash
export VISUAL_INDEX_BACKEND=byaldi
export VISUAL_INDEX_MODEL_NAME=vidore/colqwen2-v1.0
export VISUAL_INDEX_ROOT=/home/zrr/study/work2/DocuMind-MM/indexes/byaldi
EMBEDDING_DEVICES=cuda:0 EMBEDDING_USE_FP16=1 scripts/run_server_conda.sh
```

注意：Byaldi/ColQwen 首次运行会下载视觉检索模型。网络不稳定时，先手动下载模型到本地，再把 `VISUAL_INDEX_MODEL_NAME` 指向本地模型目录。

## V2 页面图问答

默认答案生成仍只用文本证据。要让 hybrid 查询把检索到的页面图交给 Ollama 视觉模型，需要准备视觉模型并开启开关：

```bash
/home/zrr/bin/ollama pull qwen2.5vl:7b

export ENABLE_VLM_ANSWER=1
export OLLAMA_VLM_MODEL=qwen2.5vl:7b
EMBEDDING_DEVICES=cuda:0 EMBEDDING_USE_FP16=1 scripts/run_server_conda.sh
```

如果视觉模型不可用，服务会自动退回文本答案，不影响 `/upload` 和 `/query`。

## 评测

先保证文档已经上传，再运行：

```bash
python scripts/evaluate_rag.py \
  --cases eval_cases.sample.jsonl \
  --modes text-rag hybrid \
  --top-k 3 \
  --output outputs/evaluation/sample_results.csv
```

输出包含 `expected_hit`、`latency_sec`、`retrieved_count`、`retrieved_page_count`，后续可以扩成 Recall@k / Evidence Hit / latency 对比表。

复杂 PDF 回归：

```bash
scripts/run_tome_eval.sh
```

运行后会生成：

- `outputs/evaluation/tome_latest.csv`
- `outputs/evaluation/tome_latest_summary.json`

当前复杂 PDF 基线目标：

- `hybrid expected_hit = 1.00`
- `hybrid answer_hit >= 0.60`
- `hybrid visual_page_hit >= 0.60`

## 一键健康检查

```bash
scripts/doctor_conda.sh --fail-on-unhealthy
```

该脚本检查：

- 主 API `/health`
- Byaldi sidecar `/health`
- `mineru` / `ollama` 可执行文件
- torch / CUDA / transformers / chromadb
- `nvidia-smi`

## GPU 检查

```bash
python - <<'PY'
import torch
print(torch.__version__, torch.version.cuda)
print(torch.cuda.is_available(), torch.cuda.device_count())
print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else "no cuda")
PY
```

如果 `nvidia-smi` 可见 GPU，但 Python 里 `torch.cuda.is_available()` 为 `False`，优先检查当前 shell 是否能访问 `/dev/nvidia*`，以及 torch/torchvision 是否为 CUDA 12.4 匹配版本。
