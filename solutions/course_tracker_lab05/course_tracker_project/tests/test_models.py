import pytest

from course_tracker.exceptions import ValidationError
from course_tracker.models import Laboratory, Student, Submission


def test_student_is_created():
    student = Student("s001", "Анна Смирнова", "P3120")
    assert student.student_id == "s001"
    assert student.full_name == "Анна Смирнова"
    assert student.active is True


def test_student_rejects_empty_id_or_name():
    with pytest.raises(ValidationError):
        Student("", "Анна Смирнова", "P3120")
    with pytest.raises(ValidationError):
        Student("s001", "   ", "P3120")


def test_laboratory_is_created_with_normalized_tags():
    lab = Laboratory(
        laboratory_id="lab_01",
        title="Базовые типы",
        max_score=100,
        deadline="2026-10-15",
        tags={"Python", "types", "python", " "},
    )
    assert lab.tags == {"python", "types"}


def test_submission_rejects_too_large_score():
    with pytest.raises(ValidationError):
        Submission(
            student_id="s001",
            laboratory_id="lab_01",
            attempt=1,
            score=101,
            max_score=100,
        )
