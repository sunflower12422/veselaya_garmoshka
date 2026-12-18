from aiogram.fsm.state import State, StatesGroup

class GameStates(StatesGroup):
    waiting_for_question = State()   # Ждём вопрос
    waiting_for_answers = State()    # Ждём варианты ответов
    waiting_for_choice = State()     # Ждём выбор второго игрока