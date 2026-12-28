import os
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
            lines = result_text.split("\n")
            result_text = "\n".join(lines[1:-1])
        
        try:
            result = json.loads(result_text)
        except json.JSONDecodeError:
            return {"error": "Не удалось распарсить ответ модели", "raw": result_text}
        
        return result


if __name__ == "__main__":
    test_task = "Добавить фильтрацию по доступности парковочных мест. Критерий приемки: отображается количество свободных парковочных мест рядом с объектом. Метрика: снижение времени ожидания парковки."
    print(f"Анализируем задачу: {test_task}\n")
    result = review_task(test_task)
    print(f"Статус: {result.get('status')}")
    print(f"Найдено дефектов: {len(result.get('defects', []))}")
    for defect in result.get('defects', []):
        print(f"\n- Цитата: \"{defect.get('quote')}\"")
        print(f"  Категория: {defect.get('category')}")
        print(f"  Критичность: {defect.get('severity')}")
        print(f"  Вопрос: {defect.get('question')}")
