"""Document loading and simple deterministic text extraction."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Iterable

import yaml
from openpyxl import load_workbook

SUPPORTED_SUFFIXES = {".md", ".txt", ".json", ".yaml", ".yml", ".xlsx"}


def iter_supported_documents(root: Path) -> Iterable[Path]:
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_SUFFIXES:
            yield path


def extract_document_text(path: Path) -> str:
    suffix = path.suffix.lower()
    if suffix in {".md", ".txt"}:
        return path.read_text(encoding="utf-8", errors="ignore")
    if suffix == ".json":
        data = json.loads(path.read_text(encoding="utf-8"))
        return json.dumps(data, sort_keys=True, ensure_ascii=False)
    if suffix in {".yaml", ".yml"}:
        data = yaml.safe_load(path.read_text(encoding="utf-8"))
        return yaml.safe_dump(data, sort_keys=True, allow_unicode=True)
    if suffix == ".xlsx":
        workbook = load_workbook(path, data_only=True, read_only=True)
        parts: list[str] = []
        for sheet in workbook.worksheets:
            parts.append(f"Sheet: {sheet.title}")
            for row in sheet.iter_rows(values_only=True):
                values = [str(value) for value in row if value is not None]
                if values:
                    parts.append(" | ".join(values))
        return "\n".join(parts)
    return ""
