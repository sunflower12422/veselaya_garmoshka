# Управление логами: вкл/выкл

_logging_enabled = True  # текущий статус


def is_logging_enabled() -> bool:
    """Активны ли логи сейчас"""
    return _logging_enabled


def get_logs_status() -> str:
    """Статус логов текстом"""
    return "активны" if _logging_enabled else "неактивны"


def toggle_logging() -> bool:
    """Переключает логи. Возвращает новое состояние"""
    global _logging_enabled
    _logging_enabled = not _logging_enabled
    return _logging_enabled


def enable_logging():
    global _logging_enabled
    _logging_enabled = True


def disable_logging():
    global _logging_enabled
    _logging_enabled = False