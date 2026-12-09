"""Задание 4. Модель предметной области"""
from dataclasses import dataclass
from typing import List, Iterator, Tuple


@dataclass
class Submission:
    student_id: str
    laboratory_id: str
    attempt: int
    score: float
    comment: str = ""

    def __post_init__(self):
        if not self.student_id or not self.laboratory_id:
            raise ValueError("Идентификаторы не могут быть пустыми")
        if self.attempt <= 0:
            raise ValueError("Номер попытки должен быть положительным")
        if not (0 <= self.score <= 100):
            raise ValueError("Результат должен быть в диапазоне от 0 до 100")
            
    def __eq__(self, other) -> bool:
        if not isinstance(other, Submission):
            return False
        return (self.student_id == other.student_id and
                self.laboratory_id == other.laboratory_id and
                self.attempt == other.attempt and
                self.score == other.score)

    def __lt__(self, other) -> bool:
        if not isinstance(other, Submission):
            return NotImplemented
        if self.attempt != other.attempt:
            return self.attempt < other.attempt
        return self.score < other.score


class Student:
    def __init__(self, student_id: str, name: str):
        if not Student.is_valid_id(student_id):
            raise ValueError("Некорректный идентификатор")
        self.student_id = student_id
        self.name = name
        self._submissions: List[Submission] = []

    @staticmethod
    def is_valid_id(student_id: str) -> bool:
        return isinstance(student_id, str) and len(student_id) > 0

    @classmethod
    def from_full_name(cls, student_id: str, full_name: str) -> "Student":
        return cls(student_id, full_name)

    def add_submission(self, submission: Submission):
        if submission.student_id != self.student_id:
            raise ValueError("Идентификатор студента в сдаче не совпадает")
        self._submissions.append(submission)

    @property
    def submissions(self) -> Tuple[Submission, ...]:
        return tuple(self._submissions)

    @property
    def average_score(self) -> float:
        if not self._submissions:
            return 0.0
        return sum(s.score for s in self._submissions) / len(self._submissions)

    def best_score(self, laboratory_id: str) -> float:
        scores = [s.score for s in self._submissions if s.laboratory_id == laboratory_id]
        return max(scores) if scores else 0.0

    def __len__(self) -> int:
        return len(self._submissions)

    def __iter__(self) -> Iterator[Submission]:
        return iter(sorted(self._submissions))

    def __str__(self) -> str:
        return f"Студент {self.name} ({self.student_id})"

    def __repr__(self) -> str:
        return f"Student(student_id={self.student_id!r}, name={self.name!r})"


class Course:
    def __init__(self):
        self._students = {}

    def add_student(self, student: Student):
        self._students[student.student_id] = student

    def get_student(self, student_id: str) -> Student:
        return self._students[student_id]

    def submit(self, submission: Submission):
        student = self.get_student(submission.student_id)
        student.add_submission(submission)

    def top_students(self, limit: int = 3) -> list:
        sorted_students = sorted(self._students.values(), key=lambda s: s.average_score, reverse=True)
        return sorted_students[:limit]

    def __contains__(self, student_id: str) -> bool:
        return student_id in self._students

    def __len__(self) -> int:
        return len(self._students)

    def __iter__(self) -> Iterator[Student]:
        return iter(self._students.values())


if __name__ == "__main__":
    course = Course()
    s1 = Student.from_full_name("s1", "Иван Иванов")
    s2 = Student("s2", "Петр Петров")
    course.add_student(s1)
    course.add_student(s2)

    course.submit(Submission("s1", "lab1", 1, 85.0))
    course.submit(Submission("s1", "lab1", 2, 95.0))
    course.submit(Submission("s2", "lab1", 1, 70.0))

    print(f"Students: {len(course)}")
    print(f"'s1' in course: {'s1' in course}")
    
    for student in course:
        print(student, f"Avg: {student.average_score}", f"Best lab1: {student.best_score('lab1')}")