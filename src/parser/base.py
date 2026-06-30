from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from src.schema import DocumentBlock


class BaseParser(ABC):
    @abstractmethod
    def parse(self, pdf_path: str | Path, doc_id: str) -> List[DocumentBlock]:
        raise NotImplementedError
