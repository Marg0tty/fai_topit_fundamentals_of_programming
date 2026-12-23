"""Сервисный слой CourseTracker: бизнес-логика, транзакции, снимки, отчеты."""

from __future__ import annotations

import copy
from contextlib import contextmanager
from typing import Any, Iterator

from .decorators import log_operation
from .exceptions import (
    DuplicateEntityError,
    EmptyHistoryError,
    EntityNotFoundError,
    ValidationError,
)
from .models import CourseState, Laboratory, Student, Submission
from .repository import JsonRepository


class CourseService:
    def __init__(self, repository: JsonRepository | None = None) -> None:
        self.repository = repository or JsonRepository()
        self.state = CourseState()
        self._snapshots: list[CourseState] = []

    def load(self) -> None:
        self.state = self.repository.load()

    def save(self) -> None:
        self.repository.save(self.state)

    def create_snapshot(self) -> None:
        self._snapshots.append(copy.deepcopy(self.state))

    def restore_snapshot(self) -> None:
        if not self._snapshots:
            raise EmptyHistoryError("История снимков пуста, откат невозможен.")
        self.state = self._snapshots.pop()

    @contextmanager
    def transaction(self) -> Iterator[None]:
        backup = copy.deepcopy(self.state)
        try:
            yield
        except Exception:
            self.state = backup
            raise

    @log_operation
    def add_student(self, student_id: str, full_name: str, group: str) -> Student:
        self.create_snapshot()
        try:
            if student_id in self.state.students:
                raise DuplicateEntityError(f"Студент с ID '{student_id}' уже существует.")
            student = Student(student_id=student_id, full_name=full_name, group=group)
            self.state.students[student.student_id] = student
            return student
        except Exception:
            self.restore_snapshot()
            raise

    def list_students(self, sort_by: str = "id") -> list[Student]:
        key_map = {
            "id": lambda s: s.student_id,
            "name": lambda s: s.full_name.lower(),
            "group": lambda s: (s.group.lower(), s.full_name.lower()),
        }
        return sorted(self.state.students.values(), key=key_map.get(sort_by, key_map["id"]))

    def get_student(self, student_id: str) -> Student:
        student = self.state.students.get(student_id)
        if not student:
            raise EntityNotFoundError(f"Студент '{student_id}' не найден.")
        return student

    def set_student_active(self, student_id: str, active: bool) -> Student:
        self.create_snapshot()
        try:
            student = self.get_student(student_id)
            student.active = active
            return student
        except Exception:
            self.restore_snapshot()
            raise

    def search_students(self, query: str) -> list[Student]:
        q = query.strip().lower()
        return [
            s
            for s in self.state.students.values()
            if q in s.student_id.lower()
            or q in s.full_name.lower()
            or q in s.group.lower()
        ]

    @log_operation
    def add_laboratory(
        self,
        laboratory_id: str,
        title: str,
        max_score: float,
        deadline: str,
        tags: set[str] | None = None,
        description: str = "",
    ) -> Laboratory:
        self.create_snapshot()
        try:
            if laboratory_id in self.state.laboratories:
                raise DuplicateEntityError(
                    f"Лабораторная с ID '{laboratory_id}' уже существует."
                )
            lab = Laboratory(
                laboratory_id=laboratory_id,
                title=title,
                max_score=max_score,
                deadline=deadline,
                tags=tags or set(),
                description=description,
            )
            self.state.laboratories[lab.laboratory_id] = lab
            return lab
        except Exception:
            self.restore_snapshot()
            raise

    def list_laboratories(self) -> list[Laboratory]:
        return sorted(self.state.laboratories.values(), key=lambda l: l.laboratory_id)

    def get_laboratory(self, laboratory_id: str) -> Laboratory:
        lab = self.state.laboratories.get(laboratory_id)
        if not lab:
            raise EntityNotFoundError(f"Лабораторная '{laboratory_id}' не найдена.")
        return lab

    def search_laboratories(self, query: str) -> list[Laboratory]:
        q = query.strip().lower()
        return [
            lab
            for lab in self.state.laboratories.values()
            if q in lab.laboratory_id.lower()
            or q in lab.title.lower()
            or q in lab.description.lower()
            or any(q in tag for tag in lab.tags)
        ]

    @log_operation
    def submit(
        self, student_id: str, laboratory_id: str, score: float, comment: str = ""
    ) -> Submission:
        self.create_snapshot()
        try:
            self.get_student(student_id)
            lab = self.get_laboratory(laboratory_id)
            prev_attempts = [
                s.attempt
                for s in self.state.iter_submissions(
                    student_id=student_id, laboratory_id=laboratory_id
                )
            ]
            next_attempt = max(prev_attempts, default=0) + 1
            submission = Submission(
                student_id=student_id,
                laboratory_id=laboratory_id,
                attempt=next_attempt,
                score=score,
                max_score=lab.max_score,
                comment=comment,
                status="submitted",
            )
            self.state.submissions.append(submission)
            return submission
        except Exception:
            self.restore_snapshot()
            raise

    def update_submission_status(
        self,
        student_id: str,
        laboratory_id: str,
        attempt: int,
        status: str,
        comment: str | None = None,
    ) -> Submission:
        self.create_snapshot()
        try:
            for sub in self.state.iter_submissions(
                student_id=student_id, laboratory_id=laboratory_id
            ):
                if sub.attempt == attempt:
                    if status not in {"submitted", "accepted", "rejected"}:
                        raise ValidationError(f"Недопустимый статус: {status}")
                    sub.status = status
                    if comment is not None:
                        sub.comment = comment
                    return sub
            raise EntityNotFoundError(
                f"Попытка №{attempt} для {student_id}/{laboratory_id} не найдена."
            )
        except Exception:
            self.restore_snapshot()
            raise

    def get_history(self, student_id: str) -> list[Submission]:
        self.get_student(student_id)
        return list(self.state.iter_submissions(student_id=student_id))

    def student_report(self, student_id: str) -> dict[str, Any]:
        student = self.get_student(student_id)
        subs = list(self.state.iter_submissions(student_id=student_id))
        by_lab: dict[str, list[Submission]] = {}
        for s in subs:
            by_lab.setdefault(s.laboratory_id, []).append(s)

        best_per_lab = {
            lab_id: max(items, key=lambda x: x.score).score
            for lab_id, items in by_lab.items()
        }
        completed_labs = len(best_per_lab)
        total_labs = len(self.state.laboratories)
        best_score = max((s.score for s in subs), default=0.0)
        avg_score = (sum(s.score for s in subs) / len(subs)) if subs else 0.0
        missing = [
            lab_id
            for lab_id in sorted(self.state.laboratories)
            if lab_id not in by_lab
        ]

        return {
            "student": student,
            "attempts_count": len(subs),
            "completed_labs": completed_labs,
            "total_labs": total_labs,
            "best_score": best_score,
            "avg_score": avg_score,
            "best_per_lab": best_per_lab,
            "missing_labs": missing,
        }

    def group_report(self) -> dict[str, Any]:
        buckets = {"0-49": 0, "50-74": 0, "75-89": 0, "90-100": 0}
        scores = [s.score for s in self.state.submissions]
        for score in scores:
            if score < 50:
                buckets["0-49"] += 1
            elif score < 75:
                buckets["50-74"] += 1
            elif score < 90:
                buckets["75-89"] += 1
            else:
                buckets["90-100"] += 1
        return {
            "students_total": len(self.state.students),
            "submissions_total": len(self.state.submissions),
            "avg_score": (sum(scores) / len(scores)) if scores else 0.0,
            "distribution": buckets,
        }

    def lab_report(self, laboratory_id: str) -> dict[str, Any]:
        lab = self.get_laboratory(laboratory_id)
        subs = list(self.state.iter_submissions(laboratory_id=laboratory_id))
        scores = [s.score for s in subs]
        return {
            "laboratory": lab,
            "attempts_count": len(subs),
            "best_score": max(scores, default=0.0),
            "avg_score": (sum(scores) / len(scores)) if scores else 0.0,
        }

    def missing_report(self) -> dict[str, list[str]]:
        result: dict[str, list[str]] = {}
        for student_id in sorted(self.state.students):
            done = {
                s.laboratory_id for s in self.state.iter_submissions(student_id=student_id)
            }
            missing = [
                lab_id for lab_id in sorted(self.state.laboratories) if lab_id not in done
            ]
            if missing:
                result[student_id] = missing
        return result

    def top_students(self, n: int = 5) -> list[tuple[Student, float]]:
        ranking: list[tuple[Student, float]] = []
        for student in self.state.students.values():
            rep = self.student_report(student.student_id)
            ranking.append((student, rep["avg_score"]))
        ranking.sort(key=lambda item: (-item[1], item[0].student_id))
        if n <= 0 or not ranking:
            return []
        cutoff = ranking[min(n - 1, len(ranking) - 1)][1]
        return [item for item in ranking if item[1] >= cutoff]

    def import_students_csv(self, path: str) -> tuple[int, list[str]]:
        rows = self.repository.read_csv_rows(path)
        accepted = 0
        errors: list[str] = []
        for idx, row in enumerate(rows, start=2):
            try:
                self.add_student(
                    student_id=row.get("student_id", ""),
                    full_name=row.get("full_name", ""),
                    group=row.get("group", ""),
                )
                accepted += 1
            except Exception as exc:
                errors.append(f"Строка {idx}: {exc}")
        return accepted, errors

    def import_submissions_csv(self, path: str) -> tuple[int, list[str]]:
        rows = self.repository.read_csv_rows(path)
        accepted = 0
        errors: list[str] = []
        for idx, row in enumerate(rows, start=2):
            try:
                self.submit(
                    student_id=row.get("student_id", ""),
                    laboratory_id=row.get("laboratory_id", ""),
                    score=float(row.get("score", "")),
                    comment=row.get("comment", ""),
                )
                accepted += 1
            except Exception as exc:
                errors.append(f"Строка {idx}: {exc}")
        return accepted, errors
