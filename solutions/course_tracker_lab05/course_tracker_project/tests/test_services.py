import pytest

from course_tracker.exceptions import DuplicateEntityError
from course_tracker.services import CourseService


def test_duplicate_student_is_rejected():
    service = CourseService()
    service.add_student("s001", "Анна Смирнова", "P3120")
    with pytest.raises(DuplicateEntityError):
        service.add_student("s001", "Иван Иванов", "P3120")


def test_multiple_attempts_and_best_average_score():
    service = CourseService()
    service.add_student("s001", "Анна Смирнова", "P3120")
    service.add_laboratory("lab_01", "Базовые типы", 100, "2026-10-15", {"python"})
    service.submit("s001", "lab_01", 60.0)
    service.submit("s001", "lab_01", 90.0)

    report = service.student_report("s001")
    assert report["attempts_count"] == 2
    assert report["best_score"] == pytest.approx(90.0)
    assert report["avg_score"] == pytest.approx(75.0)


def test_missing_laboratories():
    service = CourseService()
    service.add_student("s001", "Анна Смирнова", "P3120")
    service.add_laboratory("lab_01", "Типы", 100, "2026-10-15")
    service.add_laboratory("lab_02", "Коллекции", 100, "2026-10-25")
    service.submit("s001", "lab_01", 85.0)

    report = service.student_report("s001")
    assert report["missing_labs"] == ["lab_02"]
