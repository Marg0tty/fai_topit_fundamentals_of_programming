"""Хранилище данных с атомарным сохранением в JSON и экспортом/импортом CSV."""

from __future__ import annotations

import csv
import json
import os
import tempfile
from pathlib import Path
from typing import Any

from .exceptions import StorageError
from .models import CourseState


class JsonRepository:
    def __init__(self, path: str | Path = "data/state.json") -> None:
        self.path = Path(path)

    def load(self) -> CourseState:
        if not self.path.exists():
            return CourseState()
        try:
            with self.path.open("r", encoding="utf-8") as f:
                data = json.load(f)
            return CourseState.from_dict(data)
        except Exception as exc:
            raise StorageError(f"Не удалось загрузить состояние из {self.path}: {exc}") from exc

    def save(self, state: CourseState) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        payload = state.to_dict()
        fd, temp_name = tempfile.mkstemp(
            dir=str(self.path.parent), prefix=".tmp_", suffix=".json"
        )
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as tmp_file:
                json.dump(payload, tmp_file, ensure_ascii=False, indent=2)
                tmp_file.flush()
                os.fsync(tmp_file.fileno())
            os.replace(temp_name, self.path)
        except Exception as exc:
            if os.path.exists(temp_name):
                os.remove(temp_name)
            raise StorageError(f"Не удалось сохранить состояние в {self.path}: {exc}") from exc

    @staticmethod
    def export_json(path: str | Path, data: dict[str, Any]) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    @staticmethod
    def export_csv(path: str | Path, rows: list[dict[str, Any]]) -> None:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        if not rows:
            target.write_text("", encoding="utf-8")
            return
        fieldnames = list(rows[0].keys())
        with target.open("w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)

    @staticmethod
    def read_csv_rows(path: str | Path) -> list[dict[str, str]]:
        target = Path(path)
        if not target.exists():
            raise StorageError(f"Файл не найден: {target}")
        with target.open("r", encoding="utf-8", newline="") as f:
            return list(csv.DictReader(f))
