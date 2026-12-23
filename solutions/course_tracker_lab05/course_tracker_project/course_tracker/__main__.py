"""Точка входа для запуска: python -m course_tracker."""

from .cli import CourseTrackerCLI


def main() -> None:
    CourseTrackerCLI().run()


if __name__ == "__main__":
    main()
