"""Модели предметной области CourseTracker."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Iterator

from .exceptions import ValidationError

ALLOWED_STATUSES = {"submitted", "accepted", "rejected"}


@dataclass
class Student:
    student_id: str
    full_name: str
    group: str
    registered_at: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    active: bool = True

    def __post_init__(self) -> None:
        self.student_id = self.student_id.strip()
        self.full_name = self.full_name.strip()
        self.group = self.group.strip()

        if not self.student_id or " " in self.student_id:
            raise ValidationError(
                "Идентификатор студента не может быть пустым или содержать пробелы."
            )
        if not self.full_name:
            raise ValidationError("Полное имя студента не может быть пустым.")
        if not self.group:
            raise ValidationError("Учебная группа не может быть пустой.")

    def to_dict(self) -> dict[str, Any]:
        return {
            "student_id": self.student_id,
            "full_name": self.full_name,
            "group": self.group,
            "registered_at": self.registered_at,
            "active": self.active,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Student:
        return cls(
            student_id=str(data["student_id"]),
            full_name=str(data["full_name"]),
            group=str(data["group"]),
            registered_at=str(
                data.get("registered_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            ),
            active=bool(data.get("active", True)),
        )


@dataclass
class Laboratory:
    laboratory_id: str
    title: str
    max_score: float
    deadline: str
    tags: set[str] = field(default_factory=set)
    description: str = ""

    def __post_init__(self) -> None:
        self.laboratory_id = self.laboratory_id.strip()
        self.title = self.title.strip()
        self.deadline = self.deadline.strip()
        self.description = self.description.strip()

        if not self.laboratory_id or " " in self.laboratory_id:
            raise ValidationError(
                "Идентификатор лабораторной не может быть пустым или содержать пробелы."
            )
        if not self.title:
            raise ValidationError("Название лабораторной не может быть пустым.")
        if float(self.max_score) <= 0:
            raise ValidationError("Максимальный результат должен быть положительным.")
        self.max_score = float(self.max_score)

        normalized_tags: set[str] = set()
        for tag in self.tags:
            cleaned = str(tag).strip().lower()
            if cleaned:
                normalized_tags.add(cleaned)
        self.tags = normalized_tags

    def to_dict(self) -> dict[str, Any]:
        return {
            "laboratory_id": self.laboratory_id,
            "title": self.title,
            "description": self.description,
            "max_score": self.max_score,
            "deadline": self.deadline,
            "tags": sorted(self.tags),
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Laboratory:
        return cls(
            laboratory_id=str(data["laboratory_id"]),
            title=str(data["title"]),
            max_score=float(data["max_score"]),
            deadline=str(data["deadline"]),
            tags=set(data.get("tags", [])),
            description=str(data.get("description", "")),
        )


@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    max_score: float = 100.0
    submitted_at: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    comment: str = ""
    status: str = "submitted"

    def __post_init__(self) -> None:
        self.student_id = self.student_id.strip()
        self.laboratory_id = self.laboratory_id.strip()
        self.status = self.status.strip().lower()

        if self.attempt <= 0:
            raise ValidationError("Номер попытки должен быть положительным.")
        if self.score < 0 or self.score > self.max_score:
            raise ValidationError(
                f"Результат должен быть в диапазоне от 0 до {self.max_score}."
            )
        if self.status not in ALLOWED_STATUSES:
            raise ValidationError(
                f"Недопустимый статус '{self.status}'. Допустимые: {sorted(ALLOWED_STATUSES)}"
            )
        self.score = float(self.score)

    def to_dict(self) -> dict[str, Any]:
        return {
            "student_id": self.student_id,
            "laboratory_id": self.laboratory_id,
            "attempt": self.attempt,
            "score": self.score,
            "max_score": self.max_score,
            "submitted_at": self.submitted_at,
            "comment": self.comment,
            "status": self.status,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Submission:
        return cls(
            student_id=str(data["student_id"]),
            laboratory_id=str(data["laboratory_id"]),
            attempt=int(data["attempt"]),
            score=float(data["score"]),
            max_score=float(data.get("max_score", 100.0)),
            submitted_at=str(
                data.get("submitted_at", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
            ),
            comment=str(data.get("comment", "")),
            status=str(data.get("status", "submitted")),
        )


class CourseState:
    """Агрегированное состояние учебного курса с поддержкой итерации."""

    def __init__(self) -> None:
        self.students: dict[str, Student] = {}
        self.laboratories: dict[str, Laboratory] = {}
        self.submissions: list[Submission] = []

    def __len__(self) -> int:
        return len(self.students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self.students.values())

    def iter_submissions(
        self, student_id: str | None = None, laboratory_id: str | None = None
    ) -> Iterator[Submission]:
        for sub in self.submissions:
            if student_id is not None and sub.student_id != student_id:
                continue
            if laboratory_id is not None and sub.laboratory_id != laboratory_id:
                continue
            yield sub

    def to_dict(self) -> dict[str, Any]:
        return {
            "students": [s.to_dict() for s in self.students.values()],
            "laboratories": [lab.to_dict() for lab in self.laboratories.values()],
            "submissions": [sub.to_dict() for sub in self.submissions],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> CourseState:
        state = cls()
        for s_data in data.get("students", []):
            student = Student.from_dict(s_data)
            state.students[student.student_id] = student
        for l_data in data.get("laboratories", []):
            lab = Laboratory.from_dict(l_data)
            state.laboratories[lab.laboratory_id] = lab
        for sub_data in data.get("submissions", []):
            state.submissions.append(Submission.from_dict(sub_data))
        return state
