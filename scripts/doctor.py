from __future__ import annotations

import argparse
import json
import shutil
import subprocess
from urllib import error, request


def main() -> None:
    args = parse_args()
    report = {
        "api": get_json(f"{args.api_url.rstrip('/')}/health"),
        "byaldi": get_json(f"{args.byaldi_url.rstrip('/')}/health"),
        "executables": {
            "mineru": shutil.which("mineru"),
            "ollama": shutil.which("ollama"),
        },
        "python": python_report(),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.fail_on_unhealthy:
        assert_healthy(report)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Check DocuMind-MM runtime environment.")
    parser.add_argument("--api-url", default="http://127.0.0.1:8001")
    parser.add_argument("--byaldi-url", default="http://127.0.0.1:8011")
    parser.add_argument("--fail-on-unhealthy", action="store_true")
    return parser.parse_args()


def get_json(url: str) -> dict:
    try:
        with request.urlopen(url, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.URLError as exc:
        return {"status": "unavailable", "error": str(exc)}


def python_report() -> dict:
    report = {}
    try:
        import torch

        report["torch"] = {
            "version": torch.__version__,
            "cuda": torch.version.cuda,
            "cuda_available": torch.cuda.is_available(),
            "device_count": torch.cuda.device_count(),
            "device_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
        }
    except Exception as exc:
        report["torch"] = {"error": str(exc)}

    try:
        import transformers

        report["transformers"] = transformers.__version__
    except Exception as exc:
        report["transformers"] = {"error": str(exc)}

    try:
        import chromadb

        report["chromadb"] = chromadb.__version__
    except Exception as exc:
        report["chromadb"] = {"error": str(exc)}

    report["nvidia_smi"] = run_command(["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"])
    return report


def run_command(command: list[str]) -> str | None:
    try:
        result = subprocess.run(command, check=False, capture_output=True, text=True, timeout=10)
    except Exception:
        return None
    if result.returncode != 0:
        return None
    return result.stdout.strip()


def assert_healthy(report: dict) -> None:
    api = report.get("api", {})
    byaldi = report.get("byaldi", {})
    failures = []
    if api.get("status") != "ok":
        failures.append("api")
    if api.get("mineru_available") is not True:
        failures.append("mineru")
    if api.get("visual_index_backend") == "remote" and byaldi.get("status") != "ok":
        failures.append("byaldi")
    if failures:
        raise SystemExit(f"unhealthy components: {', '.join(failures)}")


if __name__ == "__main__":
    main()
