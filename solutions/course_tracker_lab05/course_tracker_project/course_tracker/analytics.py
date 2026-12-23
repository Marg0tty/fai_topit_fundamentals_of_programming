"""Анализ потребления памяти и сравнение списка с генератором."""

from __future__ import annotations

import sys
import tracemalloc
from typing import Any

from .models import CourseState


def get_memory_summary(state: CourseState) -> dict[str, Any]:
    tracemalloc.start()
    _ = list(state.iter_submissions())
    current_mem, peak_mem = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "students_count": len(state.students),
        "labs_count": len(state.laboratories),
        "submissions_count": len(state.submissions),
        "students_dict_bytes": sys.getsizeof(state.students),
        "labs_dict_bytes": sys.getsizeof(state.laboratories),
        "submissions_list_bytes": sys.getsizeof(state.submissions),
        "current_bytes": current_mem,
        "peak_bytes": peak_mem,
    }


def profile_list_vs_generator(state: CourseState) -> dict[str, Any]:
    tracemalloc.start()
    list_report = [
        f"{s.student_id}:{s.laboratory_id}:{s.score}" for s in state.submissions
    ]
    _, list_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    tracemalloc.start()
    gen_report = (
        f"{s.student_id}:{s.laboratory_id}:{s.score}" for s in state.iter_submissions()
    )
    gen_count = sum(1 for _ in gen_report)
    _, gen_peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    return {
        "items": gen_count,
        "list_size_bytes": sys.getsizeof(list_report),
        "list_peak_bytes": list_peak,
        "generator_size_bytes": sys.getsizeof(gen_report),
        "generator_peak_bytes": gen_peak,
    }
