"""Интерактивный консольный интерфейс CourseTracker."""

from __future__ import annotations

import shlex

from .analytics import get_memory_summary, profile_list_vs_generator
from .decorators import setup_logging
from .exceptions import CourseTrackerError
from .services import CourseService

HELP_TEXT = """
Доступные команды:
  help                                              — показать справку
  exit                                              — сохранить и выйти

Студенты:
  student add <id> "<ФИО>" <группа>                 — добавить студента
  student list [id|name|group]                      — список студентов
  student show <id>                                 — карточка студента
  student deactivate <id>                           — деактивировать студента
  student activate <id>                             — активировать студента
  student search <запрос>                           — поиск без учета регистра

Лабораторные работы:
  lab add <id> "<название>" <макс_балл> <дедлайн> <теги_через_запятую>
  lab list                                          — список работ
  lab show <id>                                     — карточка работы
  lab search <запрос>                               — поиск по названию/описанию/тегам

Попытки:
  submit <student_id> <lab_id> <балл> ["комментарий"]
  submission accept <student_id> <lab_id> <номер>
  submission reject <student_id> <lab_id> <номер> ["причина"]
  history <student_id>                              — история попыток студента

Отчеты:
  report student <id>
  report group
  report lab <id>
  report missing
  top [N]

Импорт, экспорт и снимки:
  import students <путь.csv>
  import submissions <путь.csv>
  export json <путь.json>
  export csv <путь.csv>
  save
  snapshot create
  snapshot restore
  undo

Анализ памяти:
  memory
  memory profile
""".strip()


class CourseTrackerCLI:
    def __init__(self, service: CourseService | None = None) -> None:
        self.service = service or CourseService()

    def run(self) -> None:
        setup_logging()
        self.service.load()
        print("CourseTracker 1.0")
        print("Введите help для просмотра команд.\n")

        while True:
            try:
                raw = input("course-tracker> ").strip()
            except (EOFError, KeyboardInterrupt):
                print("\nСохранение и выход...")
                self.service.save()
                print("Работа завершена.")
                break

            if not raw:
                continue

            try:
                parts = shlex.split(raw)
                if not self.dispatch(parts):
                    break
            except ValueError as exc:
                print(f"Ошибка разбора команды: {exc}")
            except CourseTrackerError as exc:
                print(f"Ошибка: {exc}")
            except Exception as exc:
                print(f"Непредвиденная ошибка: {exc}")

    def dispatch(self, parts: list[str]) -> bool:
        cmd = parts[0].lower()

        if cmd == "exit":
            self.service.save()
            print("Работа завершена.")
            return False

        match cmd:
            case "help":
                print(HELP_TEXT)
            case "save":
                self.service.save()
                print("Данные сохранены.")
            case "undo":
                self.service.restore_snapshot()
                print("Последнее изменение отменено.")
            case "snapshot":
                self._handle_snapshot(parts[1:])
            case "student":
                self._handle_student(parts[1:])
            case "lab":
                self._handle_lab(parts[1:])
            case "submit":
                self._handle_submit(parts[1:])
            case "submission":
                self._handle_submission(parts[1:])
            case "history":
                self._handle_history(parts[1:])
            case "report":
                self._handle_report(parts[1:])
            case "top":
                n = int(parts[1]) if len(parts) > 1 else 5
                leaders = self.service.top_students(n)
                for idx, (student, avg) in enumerate(leaders, start=1):
                    print(f"{idx}. {student.full_name} ({student.student_id}) — {avg:.2f}")
            case "import":
                self._handle_import(parts[1:])
            case "export":
                self._handle_export(parts[1:])
            case "memory":
                self._handle_memory(parts[1:])
            case _:
                print(f"Неизвестная команда: '{cmd}'. Введите help для списка команд.")
        return True

    def _handle_snapshot(self, args: list[str]) -> None:
        if args == ["create"]:
            self.service.create_snapshot()
            print("Снимок состояния создан.")
        elif args == ["restore"]:
            self.service.restore_snapshot()
            print("Состояние восстановлено из снимка.")
        else:
            print("Использование: snapshot create | snapshot restore")

    def _handle_student(self, args: list[str]) -> None:
        if not args:
            print("Укажите подкоманду student.")
            return
        sub = args[0]
        if sub == "add" and len(args) >= 4:
            s = self.service.add_student(args[1], args[2], args[3])
            print(f"Студент {s.student_id} добавлен.")
        elif sub == "list":
            sort_by = args[1] if len(args) > 1 else "id"
            for s in self.service.list_students(sort_by):
                status = "активен" if s.active else "неактивен"
                print(f"{s.student_id} | {s.full_name} | {s.group} | {status}")
        elif sub == "show" and len(args) >= 2:
            s = self.service.get_student(args[1])
            print(f"{s.student_id}: {s.full_name}, группа {s.group}, активен={s.active}")
        elif sub == "deactivate" and len(args) >= 2:
            s = self.service.set_student_active(args[1], False)
            print(f"Студент {s.student_id} деактивирован.")
        elif sub == "activate" and len(args) >= 2:
            s = self.service.set_student_active(args[1], True)
            print(f"Студент {s.student_id} активирован.")
        elif sub == "search" and len(args) >= 2:
            for s in self.service.search_students(args[1]):
                print(f"{s.student_id} | {s.full_name} | {s.group}")
        else:
            print("Некорректные аргументы команды student.")

    def _handle_lab(self, args: list[str]) -> None:
        if not args:
            print("Укажите подкоманду lab.")
            return
        sub = args[0]
        if sub == "add" and len(args) >= 5:
            tags = set(args[5].split(",")) if len(args) >= 6 else set()
            lab = self.service.add_laboratory(
                args[1], args[2], float(args[3]), args[4], tags=tags
            )
            print(f"Лабораторная работа {lab.laboratory_id} добавлена.")
        elif sub == "list":
            for lab in self.service.list_laboratories():
                tags_str = ",".join(sorted(lab.tags))
                print(f"{lab.laboratory_id} | {lab.title} | макс: {lab.max_score} | {tags_str}")
        elif sub == "show" and len(args) >= 2:
            lab = self.service.get_laboratory(args[1])
            print(f"{lab.laboratory_id}: {lab.title} (до {lab.deadline}, макс {lab.max_score})")
        elif sub == "search" and len(args) >= 2:
            for lab in self.service.search_laboratories(args[1]):
                print(f"{lab.laboratory_id} | {lab.title}")
        else:
            print("Некорректные аргументы команды lab.")

    def _handle_submit(self, args: list[str]) -> None:
        if len(args) < 3:
            print('Использование: submit <student_id> <lab_id> <score> ["comment"]')
            return
        comment = args[3] if len(args) >= 4 else ""
        sub = self.service.submit(args[0], args[1], float(args[2]), comment)
        print(f"Сохранена попытка № {sub.attempt}.")

    def _handle_submission(self, args: list[str]) -> None:
        if len(args) < 4:
            print("Использование: submission accept|reject <student_id> <lab_id> <номер>")
            return
        action, sid, lid, attempt = args[0], args[1], args[2], int(args[3])
        if action == "accept":
            self.service.update_submission_status(sid, lid, attempt, "accepted")
            print("Попытка принята.")
        elif action == "reject":
            comment = args[4] if len(args) >= 5 else None
            self.service.update_submission_status(sid, lid, attempt, "rejected", comment)
            print("Попытка отклонена.")
        else:
            print("Неизвестное действие для submission.")

    def _handle_history(self, args: list[str]) -> None:
        if not args:
            print("Использование: history <student_id>")
            return
        for s in self.service.get_history(args[0]):
            print(
                f"{s.laboratory_id} | попытка {s.attempt} | {s.score}/{s.max_score} "
                f"| {s.status} | {s.submitted_at} | {s.comment}"
            )

    def _handle_report(self, args: list[str]) -> None:
        if not args:
            print("Укажите тип отчета: student | group | lab | missing")
            return
        kind = args[0]
        if kind == "student" and len(args) >= 2:
            r = self.service.student_report(args[1])
            print(r["student"].full_name)
            print(f"Выполнено работ: {r['completed_labs']}/{r['total_labs']}")
            print(f"Попыток: {r['attempts_count']}")
            print(f"Лучший результат: {r['best_score']:.2f}")
            print(f"Средний результат: {r['avg_score']:.2f}")
            if r["missing_labs"]:
                print(f"Несданные работы: {', '.join(r['missing_labs'])}")
        elif kind == "group":
            r = self.service.group_report()
            print(f"Студентов: {r['students_total']}, попыток: {r['submissions_total']}")
            print(f"Средний балл: {r['avg_score']:.2f}")
            print(f"Распределение: {r['distribution']}")
        elif kind == "lab" and len(args) >= 2:
            r = self.service.lab_report(args[1])
            print(f"{r['laboratory'].title} | попыток: {r['attempts_count']}")
            print(f"Лучший: {r['best_score']:.2f} | Средний: {r['avg_score']:.2f}")
        elif kind == "missing":
            missing = self.service.missing_report()
            for sid, labs in missing.items():
                print(f"{sid}: {', '.join(labs)}")
        else:
            print("Некорректные аргументы команды report.")

    def _handle_import(self, args: list[str]) -> None:
        if len(args) < 2:
            print("Использование: import students|submissions <путь.csv>")
            return
        target, path = args[0], args[1]
        if target == "students":
            ok, errs = self.service.import_students_csv(path)
        elif target == "submissions":
            ok, errs = self.service.import_submissions_csv(path)
        else:
            print("Неизвестный тип импорта.")
            return
        print(f"Принято записей: {ok}, отклонено: {len(errs)}")
        for e in errs:
            print(f"  - {e}")

    def _handle_export(self, args: list[str]) -> None:
        if len(args) < 2:
            print("Использование: export json|csv <путь>")
            return
        fmt, path = args[0], args[1]
        if fmt == "json":
            self.service.repository.export_json(path, self.service.state.to_dict())
            print(f"Экспорт JSON выполнен: {path}")
        elif fmt == "csv":
            rows = [s.to_dict() for s in self.service.state.submissions]
            self.service.repository.export_csv(path, rows)
            print(f"Экспорт CSV выполнен: {path}")
        else:
            print("Неизвестный формат экспорта.")

    def _handle_memory(self, args: list[str]) -> None:
        if args == ["profile"]:
            prof = profile_list_vs_generator(self.service.state)
            print(f"Элементов: {prof['items']}")
            print(
                f"Список: объект={prof['list_size_bytes']} Б, пик={prof['list_peak_bytes']} Б"
            )
            print(
                f"Генератор: объект={prof['generator_size_bytes']} Б, "
                f"пик={prof['generator_peak_bytes']} Б"
            )
        else:
            info = get_memory_summary(self.service.state)
            print(f"Студенты: {info['students_count']}")
            print(f"Работы: {info['labs_count']}")
            print(f"Попытки: {info['submissions_count']}")
            print(f"Текущая память: {info['current_bytes']} Б")
            print(f"Пиковая память: {info['peak_bytes']} Б")
