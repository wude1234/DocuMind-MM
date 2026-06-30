#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${ENV_NAME:-documind_mm}"
CONDA_PREFIX_PATH="$(conda run -n "$ENV_NAME" python -c 'import sys; print(sys.prefix)')"
export LD_LIBRARY_PATH="$CONDA_PREFIX_PATH/lib:${LD_LIBRARY_PATH:-}"

conda run -n "$ENV_NAME" python -m pip install -U pip
conda run -n "$ENV_NAME" python -m pip install -r requirements.txt

conda run -n "$ENV_NAME" python - <<'PY'
import importlib.util
import sys

required = [
    "fastapi",
    "uvicorn",
    "chromadb",
    "ollama",
    "fitz",
    "PIL",
    "transformers",
    "torch",
    "torchvision",
]
missing = [name for name in required if importlib.util.find_spec(name) is None]
if missing:
    raise SystemExit(f"missing packages: {missing}")

import torch
print(f"python={sys.executable}")
print(f"torch={torch.__version__} cuda_build={torch.version.cuda}")
print(f"cuda_available={torch.cuda.is_available()} device_count={torch.cuda.device_count()}")
if torch.cuda.is_available():
    print(f"gpu={torch.cuda.get_device_name(0)}")
PY
