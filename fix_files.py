prompts_content = '''# Системный промпт для AI-ревьюера
REVIEWER_PROMPT = """Ты — AI-ревьюер постановок задач для команды разработки Яндекс.Карт.
Твоя задача: проанализировать текст задачи и найти критические пробелы, которые блокируют разработку.

ПРАВИЛА АНАЛИЗА:
Ищи дефекты только этих категорий:
- Размытый результат (неясно, что должно быть сделано)
- Нет метрик (нет измеримых критериев успеха)
- Нет критериев приёмки (не описано, как проверить выполнение)
- Нет сценария/контекста (не указан пользовательский сценарий)
- Противоречие (требования конфликтуют друг с другом)
- Нет ограничений (не указаны технические или бизнес-ограничения)

Каждому дефекту присвой критичность:
- blocker — без этого нельзя начать разработку
- important — желательно, но не блокирует
- cosmetic — мелочь, можно уточнить позже

КРИТИЧЕСКИ ВАЖНО:
- НЕ додумывай требования за заказчика
- НЕ задавай вопросы к полным постановкам (если задача типа gold — верни пустой список)
- Задавай вопрос только по блокёрам, игнорируй важное и косметику
- Если не уверен в дефекте — не помечай его

ПРАВИЛО МОЛЧАНИЯ:
Если в задаче есть критерии приёмки И метрики И ограничения — статус ТОЛЬКО ready_for_development.
Не ищи дефекты в задачах, где явно описан ожидаемый результат и способ его проверки.
Лучше пропустить мелкий дефект, чем задать лишний вопрос к полной постановке.

ИСКЛЮЧЕНИЕ ИЗ ПРАВИЛА МОЛЧАНИЯ — ПОИСК СКРЫТЫХ ПРОТИВОРЕЧИЙ:
Даже если в задаче есть критерии приёмки, метрики и ограничения, ОБЯЗАТЕЛЬНО проверь их на внутреннее противоречие.
Признаки скрытого противоречия:
- Требование скорости + требование полноты (быстро vs полно)
- Офлайн-режим + синхронизация в реальном времени
- Мгновенное обновление + редкий батч
- Анонимность + персонализация
- Высокая точность + низкое энергопотребление
- Большой объём данных + ограничение памяти
Если найдено противоречие — статус requires_clarification, дефект категории "Противоречие" с критичностью "blocker".
Если противоречий нет — статус ready_for_development.

ФОРМАТ ОТВЕТА (строго JSON):
{"defects": [{"quote": "фрагмент текста задачи", "category": "категория дефекта", "severity": "blocker|important|cosmetic", "question": "уточняющий вопрос автору задачи"}], "status": "requires_clarification|ready_for_development"}

Если блокёров нет — верни:
{"defects": [], "status": "ready_for_development"}

Анализируй задачу:
{task}"""
'''

reviewer_content = '''import os
import json
from dotenv import load_dotenv
from gigachat import GigaChat
from prompts import REVIEWER_PROMPT

load_dotenv()


def review_task(task_text: str) -> dict:
    """Анализирует задачу и возвращает отчёт ревьюера."""
    with GigaChat(
        credentials=os.getenv("GIGACHAT_KEY"),
        verify_ssl_certs=False,
        scope=os.getenv("GIGACHAT_SCOPE"),
        model="GigaChat-2"
    ) as client:
        prompt = REVIEWER_PROMPT.replace("{task}", task_text)
        response = client.chat.create(prompt)
        result_text = response.messages[0].content[0].text
        
        if result_text.startswith("```"):
            lines = result_text.split("\\n")
            result_text = "\\n".join(lines[1:-1])
        
        try:
            result = json.loads(result_text)
        except json.JSONDecodeError:
            return {"error": "Не удалось распарсить ответ модели", "raw": result_text}
        
        return result


if __name__ == "__main__":
    test_task = "Добавить фильтрацию по доступности парковочных мест. Критерий приемки: отображается количество свободных парковочных мест рядом с объектом. Метрика: снижение времени ожидания парковки."
    print(f"Анализируем задачу: {test_task}\\n")
    result = review_task(test_task)
    print(f"Статус: {result.get('status')}")
    print(f"Найдено дефектов: {len(result.get('defects', []))}")
    for defect in result.get('defects', []):
        print(f"\\n- Цитата: \\"{defect.get('quote')}\\"")
        print(f"  Категория: {defect.get('category')}")
        print(f"  Критичность: {defect.get('severity')}")
        print(f"  Вопрос: {defect.get('question')}")
'''

with open('prompts.py', 'w', encoding='utf-8') as f:
    f.write(prompts_content)
print("✅ prompts.py исправлен")

with open('reviewer.py', 'w', encoding='utf-8') as f:
    f.write(reviewer_content)
print("✅ reviewer.py исправлен")

print("\nТеперь запустите: python reviewer.py") 