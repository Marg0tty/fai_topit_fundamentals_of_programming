"""Декораторы для логирования и измерения выполнения операций."""

from __future__ import annotations

import functools
import logging
import os
import time
from typing import Any, Callable, TypeVar

F = TypeVar("F", bound=Callable[..., Any])
logger = logging.getLogger("course_tracker")


def setup_logging(log_file: str = "data/course_tracker.log") -> None:
    os.makedirs(os.path.dirname(log_file) or ".", exist_ok=True)
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        encoding="utf-8",
    )


def log_operation(func: F) -> F:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        start = time.perf_counter()
        logger.info("Вызов %s", func.__name__)
        try:
            result = func(*args, **kwargs)
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.info("Успешно: %s (%.2f мс)", func.__name__, elapsed_ms)
            return result
        except Exception as exc:
            logger.error("Ошибка в %s: %s", func.__name__, exc)
            raise

    return wrapper  # type: ignore[return-value]
