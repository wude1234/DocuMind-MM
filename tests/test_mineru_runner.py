from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

import pytest

from src.parser.mineru_runner import MinerURunner, MinerURunnerError


def test_mineru_runner_success(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(shutil, "which", lambda executable: "/usr/bin/mineru")

    def fake_run(cmd, capture_output, text, timeout):
        assert timeout == 600
        return subprocess.CompletedProcess(cmd, 0, stdout="ok", stderr="")

    monkeypatch.setattr(subprocess, "run", fake_run)
    runner = MinerURunner(executable="mineru")
    assert runner.is_available() is True
    output = runner.run(tmp_path / "input.pdf", tmp_path / "output")
    assert output == tmp_path / "output"


def test_mineru_runner_failure(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(shutil, "which", lambda executable: "/usr/bin/mineru")

    def fake_run(cmd, capture_output, text, timeout):
        return subprocess.CompletedProcess(cmd, 1, stdout="", stderr="boom")

    monkeypatch.setattr(subprocess, "run", fake_run)
    runner = MinerURunner(executable="mineru")
    with pytest.raises(MinerURunnerError):
        runner.run(tmp_path / "input.pdf", tmp_path / "output")


def test_mineru_runner_missing_executable(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(shutil, "which", lambda executable: None)
    runner = MinerURunner(executable="missing-mineru")
    assert runner.is_available() is False

    with pytest.raises(MinerURunnerError, match="executable not found"):
        runner.run(tmp_path / "input.pdf", tmp_path / "output")


def test_mineru_runner_timeout(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setattr(shutil, "which", lambda executable: "/usr/bin/mineru")

    def fake_run(cmd, capture_output, text, timeout):
        raise subprocess.TimeoutExpired(cmd, timeout, output="partial", stderr="timeout")

    monkeypatch.setattr(subprocess, "run", fake_run)
    runner = MinerURunner(executable="mineru", timeout_sec=1)

    with pytest.raises(MinerURunnerError, match="timed out after 1s"):
        runner.run(tmp_path / "input.pdf", tmp_path / "output")
