import html

def format_history(history: list) -> str:
    if not history:
        return "📜 История пуста."

    text = "📜 <b>РАЗВОРАЧИВАЕМ ГАРМОШКУ!</b>\n\n"
    for i, r in enumerate(history, 1):
        q = html.escape(r['question'])
        a = html.escape(r['answer'])
        text += f"{i}. {r['question_player']} → {r['answer_player']}\n"
        text += f"   ❓ {q}\n"
        text += f"   ✅ {a}\n\n"

    text += "😂 <b>Весёлая Гармошка готова!</b>"
    return text