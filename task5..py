"""Задание 5. Расширяемый журнал учебного курса"""
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Iterator, Callable
import time


class CourseEvent(ABC):
    def __init__(self):
        self._timestamp = datetime.now()
        
    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    @property
    @abstractmethod
    def student_id(self) -> str:
        pass

    @abstractmethod
    def describe(self) -> str:
        pass


class SubmissionEvent(CourseEvent):
    def __init__(self, student_id: str, laboratory_id: str, score: float):
        super().__init__()
        self._student_id = student_id
        self.laboratory_id = laboratory_id
        self.score = score

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"Студент {self.student_id} сдал {self.laboratory_id} на {self.score} баллов"


class AttendanceEvent(CourseEvent):
    def __init__(self, student_id: str, attended: bool):
        super().__init__()
        self._student_id = student_id
        self.attended = attended

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        status = "посетил" if self.attended else "пропустил"
        return f"Студент {self.student_id} {status} занятие"


class CommentEvent(CourseEvent):
    def __init__(self, student_id: str, comment: str):
        super().__init__()
        self._student_id = student_id
        self.comment = comment

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"Студент {self.student_id} получил комментарий: {self.comment}"


class DeadlineEvent(CourseEvent):
    """Практическое расширение: событие дедлайна."""
    def __init__(self, laboratory_id: str, deadline_date: str):
        super().__init__()
        self.laboratory_id = laboratory_id
        self.deadline_date = deadline_date
        self._student_id = "ALL"

    @property
    def student_id(self) -> str:
        return self._student_id

    def describe(self) -> str:
        return f"Дедлайн для {self.laboratory_id} наступает {self.deadline_date}"


class CourseJournal:
    def __init__(self):
        self._events: List[CourseEvent] = []

    def add_event(self, event: CourseEvent):
        self._events.append(event)

    def __len__(self) -> int:
        return len(self._events)

    def __iter__(self) -> Iterator[CourseEvent]:
        return iter(self._events)

    def __getitem__(self, index):
        return self._events[index]

    def __str__(self) -> str:
        return f"Журнал с {len(self)} событиями"

    def __repr__(self) -> str:
        return f"CourseJournal(events={len(self)})"

    def events_for_student(self, student_id: str) -> Iterator[CourseEvent]:
        for event in self._events:
            if event.student_id == student_id:
                yield event

    def events_by_type(self, event_type: type) -> Iterator[CourseEvent]:
        for event in self._events:
            if isinstance(event, event_type):
                yield event

    def summary(self) -> dict:
        summary = {}
        for event in self._events:
            t_name = type(event).__name__
            summary[t_name] = summary.get(t_name, 0) + 1
        return summary


def render_timeline(events: List[CourseEvent]) -> str:
    """Формирует временную шкалу без использования isinstance."""
    lines = []
    for event in events:
        lines.append(f"[{event.timestamp:%H:%M:%S}] {event.describe()}")
    return "\n".join(lines)


class ScoreView:
    def __init__(self, journal: CourseJournal):
        self._journal = journal

    def __iter__(self) -> Iterator[float]:
        for event in self._journal:
            if isinstance(event, SubmissionEvent):
                yield event.score


class FilteredJournalView:
    """Практическое расширение: ленивое представление с предикатом."""
    def __init__(self, journal: CourseJournal, predicate: Callable[[CourseEvent], bool]):
        self._journal = journal
        self._predicate = predicate

    def __iter__(self) -> Iterator[CourseEvent]:
        for event in self._journal:
            if self._predicate(event):
                yield event


if __name__ == "__main__":
    journal = CourseJournal()
    journal.add_event(SubmissionEvent("s1", "lab1", 85.0))
    journal.add_event(AttendanceEvent("s1", True))
    journal.add_event(SubmissionEvent("s2", "lab1", 70.0))
    journal.add_event(AttendanceEvent("s2", False))
    journal.add_event(CommentEvent("s1", "Отличная работа!"))
    journal.add_event(SubmissionEvent("s1", "lab1", 95.0))
    journal.add_event(DeadlineEvent("lab1", "2026-12-31"))
    
    print(journal)
    print("\n--- Timeline ---")
    print(render_timeline(journal))
    
    print("\n--- Events for s1 ---")
    for ev in journal.events_for_student("s1"):
        print(ev.describe())
        
    print("\n--- Submissions ---")
    for ev in journal.events_by_type(SubmissionEvent):
        print(ev.describe())

    print("\n--- Slice [1:4] ---")
    for ev in journal[1:4]:
        print(ev.describe())

    print("\n--- ScoreView ---")
    scores = ScoreView(journal)
    print(list(scores))
    print(list(scores)) # повторный обход работает!

    print("\n--- FilteredJournalView (lambda) ---")
    filtered = FilteredJournalView(journal, lambda e: isinstance(e, SubmissionEvent) and e.score > 80)
    for ev in filtered:
        print(ev.describe())