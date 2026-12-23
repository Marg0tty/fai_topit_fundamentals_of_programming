"""Иерархия исключений предметной области CourseTracker."""


class CourseTrackerError(Exception):
    """Базовое исключение приложения."""


class ValidationError(CourseTrackerError):
    """Ошибка валидации входных данных или инвариантов."""


class EntityNotFoundError(CourseTrackerError):
    """Запрашиваемая сущность не найдена."""


class DuplicateEntityError(CourseTrackerError):
    """Попытка создать сущность с уже существующим идентификатором."""


class StorageError(CourseTrackerError):
    """Ошибка при чтении, записи или импорте/экспорте данных."""


class EmptyHistoryError(CourseTrackerError):
    """Нет сохраненных снимков состояния для отката."""
