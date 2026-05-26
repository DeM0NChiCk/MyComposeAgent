import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from typing import TypedDict
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langfuse.langchain import CallbackHandler

load_dotenv()

langfuse_handler = CallbackHandler()

# ==========================================
# 1. ПОДКЛЮЧЕНИЕ К НАШЕЙ ЛОКАЛЬНОЙ LLM
# ==========================================
llm = ChatOpenAI(
    base_url="http://localhost:8080/v1",  # Адрес нашего локального Docker-контейнера
    api_key="not-needed",  # Ключ не нужен, так как всё локально
    model="qwen2.5-coder-7b-instruct",  # Имя скачанной модели
    temperature=0.2,  # температура (0.2)
)

# ==========================================
# 2. СОЗДАНИЕ СКИЛЛОВ (TOOLS) ДЛЯ АГЕНТОВ
# ==========================================

@tool
def read_knowledge_base(file_name: str) -> str:
    """
    Полезный инструмент для чтения документации.
    Доступные файлы:
    - compose_rules.md: Базовые правила Jetpack Compose, архитектура и управление состоянием.
    - ui_components.md: Правила дизайна, Material 3, создание кнопок и списков.
    - review_checklist.md: Чек-лист для проверки написанного кода.
    """
    file_path = os.path.join("knowledge_base", file_name)
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Ошибка: Файл {file_name} не найден. Проверьте название."


@tool
def save_kotlin_code(code: str, file_name: str = "ResultScreen.kt") -> str:
    """
    Инструмент для сохранения готового Kotlin кода в файл.
    """
    os.makedirs("output", exist_ok=True)
    file_path = os.path.join("output", file_name)
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(code)
    return f"Код успешно сохранен в файл: {file_path}"


# ==========================================
# 3. КРАТКОСРОЧНАЯ ПАМЯТЬ СИСТЕМЫ (STATE)
# ==========================================
# Это "оперативная память" наших агентов. Они передают ее друг другу.
class AgentState(TypedDict):
    task: str               # Что просит пользователь
    architect_plan: str     # План, который составит Архитектор
    kotlin_code: str        # Код, который напишет Кодер
    review_feedback: str    # Замечания от Критика
    revision_count: int     # Количество попыток исправить код


# ==========================================
# 4. УЗЛЫ ГРАФА (НАШИ АГЕНТЫ)
# ==========================================

def architect_node(state: AgentState):
    print("\n[🧠 АРХИТЕКТОР] Думает над задачей...")
    # Архитектор использует свой скилл для чтения базы знаний (Долгосрочная память)
    rules = read_knowledge_base.invoke("compose_rules.md")
    ui_guidelines = read_knowledge_base.invoke("ui_components.md")

    prompt = f"""Ты — Android Архитектор.
    Твоя задача: {state['task']}
    Вот правила проекта:
    {rules}
    {ui_guidelines}

    Напиши подробный архитектурный план: какие нужны Composable функции, как передается состояние (State) и какие нужны параметры. Не пиши сам код, только план!"""

    response = llm.invoke(prompt)
    print("[🧠 АРХИТЕКТОР] План готов.")
    return {"architect_plan": response.content}


def coder_node(state: AgentState):
    print("\n[👨‍💻 КОДЕР] Пишет код...")
    # Если есть отзыв от Критика - Кодер должен его учесть!
    feedback_prompt = f"ВНИМАНИЕ! Исправь ошибки по этому отзыву от Критика: {state.get('review_feedback', '')}" if state.get(
        'review_feedback') else ""

    prompt = f"""Ты — Senior Android Разработчик. 
    Напиши код на Kotlin Jetpack Compose строго по этому плану:
    {state['architect_plan']}

    {feedback_prompt}

    Пиши только чистый Kotlin код! Никаких рассуждений."""

    response = llm.invoke(prompt)

    # Кодер использует свой скилл, чтобы сохранить файл
    save_message = save_kotlin_code.invoke({"code": response.content})
    print(f"[👨‍💻 КОДЕР] {save_message}")

    # Увеличиваем счетчик попыток
    current_count = state.get('revision_count', 0)
    return {"kotlin_code": response.content, "revision_count": current_count + 1}


def reviewer_node(state: AgentState):
    print("\n[🕵️ КРИТИК] Проверяет код...")
    checklist = read_knowledge_base.invoke("review_checklist.md")

    # ИСПРАВЛЕНИЕ 1: Добавляем state['task'], чтобы Критик знал изначальную цель!
    prompt = f"""Ты — строгий Senior Code Reviewer.

    Оригинальная задача от пользователя: 
    "{state['task']}"

    Написанный код:
    {state['kotlin_code']}

    Чек-лист правил архитектуры:
    {checklist}

    ТВОЙ АЛГОРИТМ РАБОТЫ:
    Шаг 1: Проверь, выполнены ли специфичные требования из Оригинальной задачи (например, использование animateContentSize, LazyColumn и т.д.).
    Шаг 2: Пройдись по каждому пункту Чек-листа и проверь код на нарушения (ViewModel в UI, отсутствие key в списках, забытый modifier).

    РЕЗУЛЬТАТ:
    Если ты нашел ХОТЯ БЫ ОДНУ ошибку, отсутствие нужного импорта или нарушение правил, подробно опиши их для Кодера.
    ТОЛЬКО ЕСЛИ код идеален, содержит все нужные элементы из задачи и не нарушает чек-лист, напиши в самом конце своего ответа ровно одно слово: APPROVE."""

    response = llm.invoke(prompt)
    print(f"[🕵️ КРИТИК] Вердикт вынесен.")
    return {"review_feedback": response.content}


# ==========================================
# 5. РОУТИНГ (ЛОГИКА ПЕРЕХОДОВ)
# ==========================================
def review_router(state: AgentState):
    feedback = state['review_feedback']
    count = state.get('revision_count', 0)

    # Теперь мы проверяем, не просочилось ли слово APPROVE случайно,
    # и смотрим, есть ли в отзыве реальная критика
    if "APPROVE" in feedback.upper() and len(feedback) < 150:
        print("\n✅ Критик: КОД ПРИНЯТ! Идеальная работа.")
        return END
    elif count >= 3:
        print(f"\n⚠️ Критик: Достигнут лимит попыток ({count}). Оставляем как есть.")
        return END
    else:
        print(f"\n❌ Критик: НАЙДЕНЫ ОШИБКИ! Отправляю Кодеру на доработку (Попытка {count + 1})...")
        # Выведем кусок отзыва критика, чтобы мы видели, за что он ругает Кодера
        print(f"Причина возврата: {feedback[:200]}...")
        return "coder"

# ==========================================
# 6. СБОРКА ГРАФА И ЗАПУСК
# ==========================================
# Инициализация графа
workflow = StateGraph(AgentState)

# Добавляем наших агентов
workflow.add_node("architect", architect_node)
workflow.add_node("coder", coder_node)
workflow.add_node("reviewer", reviewer_node)

# Строим связи (Sequence Flow)
workflow.set_entry_point("architect") # Начинаем с архитектора
workflow.add_edge("architect", "coder") # Архитектор передает работу кодеру
workflow.add_edge("coder", "reviewer")  # Кодер передает код критику

# Добавляем условный переход от Критика (либо обратно к кодеру, либо конец)
workflow.add_conditional_edges("reviewer", review_router)

# Подключаем менеджер памяти (MemorySaver) для хранения состояния между узлами
memory = MemorySaver()
app = workflow.compile(checkpointer=memory)

if __name__ == "__main__":
    print("🚀 Запуск Мультиагентной Системы Compose-Генератора!")

    # Наша тестовая задача для агентов
    # initial_state = {
    #     "task": "Напиши экран авторизации. Должно быть два поля ввода (Login, Password) и кнопка 'Войти'. Придумай красивый UI.",
    #     "revision_count": 0
    # }

    # initial_state = {
    #     "task": "Напиши экран со списком настроек пользователя. Используй LazyColumn. Каждый элемент списка должен быть 'expandable' (раскрывающимся). По клику на элемент он должен плавно раскрываться (используй animateContentSize), показывая дополнительное описание. Данные замокай.",
    #     "revision_count": 0
    # }

    initial_state = {
        "task": "Cоздать экран профиля. В нём будет картинка в самом вверху, ниже имя, логин. После логика будет список заказов в котором будет id, название и дата",
        "revision_count": 0
    }

    print("\n--- СХЕМА НАШЕГО ГРАФА ---")
    print(app.get_graph().draw_mermaid())
    print("--------------------------\n")

    # Запускаем графовый процесс (thread_id нужен для работы памяти)
    config = {
        "configurable": {"thread_id": "session_3"},
        "callbacks": [langfuse_handler]  # Передаем обработчик Langfuse!
    }
    final_state = app.invoke(initial_state, config=config)

    print("\n🎉 Работа завершена! Результат лежит в папке output/ResultScreen.kt")
