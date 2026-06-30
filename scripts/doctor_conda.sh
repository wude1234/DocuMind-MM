#!/usr/bin/env bash
set -euo pipefail

ENV_NAME="${DOCUMIND_ENV_NAME:-documind_mm}"

cd /home/zrr/study/work2/DocuMind-MM
conda run --no-capture-output -n "$ENV_NAME" python scripts/doctor.py "$@"
