from .log_control import get_logs_status, toggle_logging


def ask_activate_logs() -> str:
    """Возвращает текст вопроса с текущим статусом"""
    status = get_logs_status()
    return (
        "⚙️ <b>Активировать логи?</b>\n\n"
        f"Текущий статус: <b>{status}</b>\n\n"
        "Ответь:\n"
        "• <b>да</b> — включить\n"
        "• <b>нет</b> — выключить"
    )


def handle_logs_answer(answer: str) -> str:
    """Обрабатывает ответ пользователя (да/нет)"""
    answer = answer.strip().lower()

    if answer in ("да", "yes", "y", "1", "вкл"):
        if get_logs_status() == "активны":
            return "ℹ️ Логи уже активны."
        toggle_logging()
        return "✅ Логи включены."

    if answer in ("нет", "no", "n", "0", "выкл"):
        if get_logs_status() == "неактивны":
            return "ℹ️ Логи уже неактивны."
        toggle_logging()
        return "🚫 Логи выключены."

    return "❓ Не понял. Напиши «да» или «нет»."