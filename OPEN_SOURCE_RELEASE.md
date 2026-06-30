# Open Source Release Checklist

This document defines what should be included when publishing DocuMind-MM and
what must stay private.

## Public Release Goal

Publish DocuMind-MM as a reproducible multimodal RAG project for a Milvus
private-deployment and technical-support scenario.

The public release should show:

- The system implementation.
- The curated Milvus POC dataset design.
- The fixed evaluation cases.
- The benchmark metric summaries.
- Scripts to regenerate PDFs, indexes, and evaluation outputs locally.

The public release should not include personal interview materials, resume
files, local indexes, rendered page images, cache files, or large generated
outputs.

## Include

Code and application:

- `src/`
- `scripts/`
- `static/`
- `tests/`
- `api.py`
- `requirements.txt`
- `constraints-cu124.txt`
- `pytest.ini`
- `CONDA_ENV.md`
- `README.md`

Project and algorithm documents:

- `MILVUS_DATASET_CARD.md`
- `MILVUS_SUPPORT_RAG_ALGORITHM_DESIGN.md`
- `MILVUS_SUPPORT_RAG_PROJECT_SUMMARY.md`
- `MILVUS_SUPPORT_RAG_QA_EXAMPLES.md`
- `DEV_STATUS.md` if it does not contain personal notes.
- `MODEL_ARCHITECTURE_ANALYSIS.md` if it does not contain private interview
  content.

Dataset and evaluation files:

- `eval_cases.milvus.jsonl`
- `eval_cases.milvus.visual_167.jsonl`
- `eval_cases.sample.jsonl`
- `data/milvus_poc/manifest.json`
- `data/milvus_poc/source_docs/`
- `outputs/evaluation/*_metrics.json`
- `outputs/evaluation/*_results.md`
- `outputs/evaluation/*_failure_report.md`

These files are small and useful for reproducibility.

## Exclude

Personal and interview files:

- `INTERVIEW_*.md`
- `RESUME_*.md`
- `*面试*`
- `*简历*`
- `*张瑞瑞*`
- `多模态算法-张瑞瑞-南航研究生.pdf`

Large/generated artifacts:

- `*.pdf`
- `pdf/`
- `data/milvus_poc/pdfs/`
- `data/blocks/`
- `data/mineru_outputs/`
- `data/page_images/`
- `data/raw_docs/`
- `data/registry/`
- `indexes/`
- `.byaldi/`
- `outputs/` except selected small benchmark summaries.
- `logs/`
- `tmp/`
- `__pycache__/`
- `.pytest_cache/`
- `.venv/`

Secrets and local configuration:

- `.env`
- `.env.*`
- `*.key`
- `*.pem`
- files containing API keys, tokens, passwords, or private endpoints.

## Data Policy

The public data should be the curated POC layer, not a dump of local generated
artifacts.

Recommended public data:

1. `eval_cases.milvus.jsonl`
   - 500 fixed evaluation cases.
   - 333 non-visual/text-support cases.
   - 167 visual-page cases.

2. `eval_cases.milvus.visual_167.jsonl`
   - A convenience subset for VLM evaluation.

3. `data/milvus_poc/source_docs/`
   - Curated support notes derived from public Milvus documentation.
   - Keep source attribution in `MILVUS_DATASET_CARD.md`.

4. `data/milvus_poc/manifest.json`
   - Document IDs, metadata, and source references.

5. Small benchmark summaries under `outputs/evaluation/`.
   - Metrics and markdown summaries are okay.
   - Full generated indexes, page images, and bulk CSV outputs should not be
     committed by default.

Do not publish local generated binary PDFs unless you explicitly want to
distribute a ready-to-run demo dataset. Prefer publishing the generation script
and source docs so users can rebuild PDFs locally.

## Attribution

The curated Milvus POC dataset is derived from public Milvus documentation.
Keep `NOTICE` and `MILVUS_DATASET_CARD.md` in the release. Each curated document
should retain its source URL in the manifest or dataset card.

## Suggested Release Steps

From the project directory:

```bash
git init
git status --short
git add .gitignore NOTICE OPEN_SOURCE_RELEASE.md
git add api.py src scripts static tests requirements.txt constraints-cu124.txt pytest.ini README.md CONDA_ENV.md
git add MILVUS_DATASET_CARD.md MILVUS_SUPPORT_RAG_ALGORITHM_DESIGN.md MILVUS_SUPPORT_RAG_PROJECT_SUMMARY.md MILVUS_SUPPORT_RAG_QA_EXAMPLES.md
git add eval_cases.milvus.jsonl eval_cases.milvus.visual_167.jsonl eval_cases.sample.jsonl
git add data/milvus_poc/manifest.json data/milvus_poc/source_docs
git add outputs/evaluation/*_metrics.json outputs/evaluation/*_results.md outputs/evaluation/*_failure_report.md
git status --short
```

Before committing, verify that the staged files do not include interview,
resume, PDF, index, cache, or local output files:

```bash
git diff --cached --name-only | rg "INTERVIEW|RESUME|面试|简历|张瑞瑞|\\.pdf$|indexes/|\\.byaldi/|data/page_images|data/mineru_outputs|data/blocks|data/registry|\\.env|token|secret|key"
```

If the command prints anything sensitive, unstage it before committing.

Then commit and push:

```bash
git commit -m "Initial open-source release"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

## Recommended README Note

Add or keep a note like this in the README:

```text
The Milvus support dataset in this repository is a curated POC dataset derived
from public Milvus documentation. It is intended for reproducible RAG evaluation
and does not contain private company data. Generated PDF files, indexes, page
images, and local evaluation outputs are excluded from the repository and can be
rebuilt with the provided scripts.
```
