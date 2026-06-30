from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path


class MinerURunnerError(RuntimeError):
    pass


class MinerURunner:
    def __init__(self, executable: str = "mineru", timeout_sec: int = 600) -> None:
        self.executable = executable
        self.timeout_sec = timeout_sec

    def is_available(self) -> bool:
        return self._resolve_executable() is not None

    def resolved_executable(self) -> str | None:
        return self._resolve_executable()

    def run(self, input_path: str | Path, output_path: str | Path, backend: str = "pipeline") -> Path:
        output_path = Path(output_path)
        output_path.mkdir(parents=True, exist_ok=True)

        executable = self._resolve_executable()
        if executable is None:
            raise MinerURunnerError(
                f"MinerU executable not found: {self.executable}. "
                "Set MINERU_EXECUTABLE to a valid path or install the CLI."
            )

        cmd = [
            executable,
            "-p",
            str(input_path),
            "-o",
            str(output_path),
            "-b",
            backend,
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout_sec,
            )
        except subprocess.TimeoutExpired as exc:
            raise MinerURunnerError(
                f"MinerU timed out after {self.timeout_sec}s: {self._format_command(cmd)}"
            ) from exc
        except FileNotFoundError as exc:
            raise MinerURunnerError(
                f"MinerU executable could not be launched: {self._format_command(cmd)}"
            ) from exc

        if result.returncode != 0:
            raise MinerURunnerError(
                "MinerU failed with code "
                f"{result.returncode}: {self._format_result(result)}"
            )

        return output_path

    def _resolve_executable(self) -> str | None:
        candidate = Path(self.executable).expanduser()
        if candidate.is_file() and candidate.exists() and os.access(candidate, os.X_OK):
            return str(candidate)
        return shutil.which(self.executable)

    def _format_command(self, cmd: list[str]) -> str:
        return " ".join(cmd)

    def _format_result(self, result: subprocess.CompletedProcess) -> str:
        stderr = (result.stderr or "").strip()
        stdout = (result.stdout or "").strip()
        if stderr and stdout:
            return f"stderr={stderr!r}; stdout={stdout!r}"
        if stderr:
            return f"stderr={stderr!r}"
        if stdout:
            return f"stdout={stdout!r}"
        return "no stdout/stderr"
