import os
from langchain_openai import ChatOpenAI


def evaluate_code():
    print("⚖️ Запуск системы оценки (Evals: LLM-as-a-Judge)...")

    # Подключаемся к нашей же локальной модели (она будет судьей)
    llm = ChatOpenAI(
        base_url="http://localhost:8080/v1",
        api_key="not-needed",
        model="qwen2.5-coder-7b-instruct",
        temperature=0.0  # Оценка должна быть детерминированной (0.0)
    )

    # Читаем результат работы наших агентов
    file_path = os.path.join("output", "ResultScreen.kt")
    if not os.path.exists(file_path):
        print("❌ Файл с кодом не найден. Сначала запустите agent_system.py")
        return

    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()

    # Промпт для судьи
    eval_prompt = f"""Ты — независимый эксперт по оценке качества кода (LLM-as-a-Judge).
    Твоя задача — оценить сгенерированный Kotlin-код для Jetpack Compose по 3 метрикам.
    Оценивай строго по шкале от 1 до 5.

    КОД ДЛЯ ОЦЕНКИ:
    {code}

    МЕТРИКИ:
    1. Compilation (Компилируемость): Насколько вероятно, что этот код скомпилируется без ошибок? (Есть ли импорты, нет ли несуществующих функций).
    2. Compose Best Practices: Соблюдены ли правила Compose? (Использование modifier, отсутствие бизнес-логики в UI).
    3. UI/UX: Насколько адекватно продуманы элементы интерфейса и отступы?

    ФОРМАТ ОТВЕТА:
    Верни ответ СТРОГО в таком формате:
    Compilation: [Оценка 1-5]/5 - [Краткое пояснение]
    Compose Best Practices: [Оценка 1-5]/5 - [Краткое пояснение]
    UI/UX: [Оценка 1-5]/5 - [Краткое пояснение]
    TOTAL SCORE: [Сумма]/15
    """

    response = llm.invoke(eval_prompt)
    print("\n📊 РЕЗУЛЬТАТЫ ОЦЕНКИ (EVALS):")
    print(response.content)


if __name__ == "__main__":
    evaluate_code()