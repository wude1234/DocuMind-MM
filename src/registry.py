from __future__ import annotations

import json
from pathlib import Path
from typing import Any


class JsonRegistry:
    def __init__(self, path: str | Path) -> None:
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._items: dict[str, dict[str, Any]] = self._load()

    def all(self) -> list[dict[str, Any]]:
        self._items = self._load()
        return list(self._items.values())

    def get(self, key: str) -> dict[str, Any] | None:
        self._items = self._load()
        return self._items.get(key)

    def set(self, key: str, value: dict[str, Any]) -> None:
        self._items = self._load()
        self._items[key] = value
        self.save()

    def delete(self, key: str) -> bool:
        self._items = self._load()
        if key not in self._items:
            return False
        del self._items[key]
        self.save()
        return True

    def as_dict(self) -> dict[str, dict[str, Any]]:
        self._items = self._load()
        return self._items

    def save(self) -> None:
        tmp_path = self.path.with_suffix(f"{self.path.suffix}.tmp")
        tmp_path.write_text(
            json.dumps(self._items, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        tmp_path.replace(self.path)

    def _load(self) -> dict[str, dict[str, Any]]:
        if not self.path.exists():
            return {}
        try:
            payload = json.loads(self.path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return {}
        if not isinstance(payload, dict):
            return {}
        return {str(key): dict(value) for key, value in payload.items() if isinstance(value, dict)}
