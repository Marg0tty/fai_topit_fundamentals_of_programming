# CourseTracker

Консольное приложение для учета студентов, лабораторных работ, попыток сдачи и аналитики успеваемости.

## Требования и запуск

- Python 3.10+
- Зависимости для тестов: `pytest`

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install pytest
python -m course_tracker
```

## Запуск тестов

```bash
pytest -v
```

## Архитектура

- `models.py` — сущности `Student`, `Laboratory`, `Submission`, `CourseState`.
- `exceptions.py` — иерархия доменных исключений.
- `repository.py` — атомарное сохранение JSON (`tempfile` + `os.replace`) и CSV I/O.
- `services.py` — бизнес-логика, снимки, транзакции, отчеты.
- `analytics.py` — замеры памяти через `sys.getsizeof()` и `tracemalloc`.
- `decorators.py` — логирование операций в файл.
- `cli.py` — интерактивный цикл на `shlex.split()` и `match/case`.
