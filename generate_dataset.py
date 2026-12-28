import os
import json
from dotenv import load_dotenv
from gigachat import GigaChat

load_dotenv()

PROMPT = """Ты — эксперт по требованиям к ПО. Сгенерируй 50 примеров постановок задач для команды разработки Яндекс.Карт.

Правила генерации:
1. 20 задач типа "raw" — сырые, с блокёрами (нет метрик, нет критериев приёмки, размытый результат). Пример: "Ускорить поиск".
2. 20 задач типа "gold" — эталонные, полные, без блокёров. Пример: "Добавить кнопку 'Поделиться' в карточку места. Критерий приёмки: ссылка копируется в буфер. Ограничение: только для авторизованных."
3. 10 задач типа "contradiction" — с внутренними противоречиями. Пример: "Сделать мгновенный поиск с полной индексацией всех POI мира".

Формат ответа — СТРОГО JSON-массив без пояснений:
[
  {
    "id": 1,
    "task": "текст задачи",
    "type": "raw|gold|contradiction",
    "expected_questions": число вопросов, которые должен задать ревьюер (0 для gold, 1-3 для остальных)
  },
  ...
]

Темы задач: поиск на карте, POI, маршруты, навигация, фильтры, слои карты, карточки мест, отзывы, авторизация, кэширование, производительность, офлайн-режим.

Выведи только JSON, без markdown-разметки, без пояснений."""

with GigaChat(
    credentials=os.getenv("GIGACHAT_KEY"),
    verify_ssl_certs=False,
    scope=os.getenv("GIGACHAT_SCOPE"),
    model="GigaChat-2"
) as client:
    response = client.chat.create(PROMPT)
    text = response.messages[0].content[0].text

# Чистим ответ от markdown-обёрток, если модель их добавила
if text.startswith("```"):
    lines = text.split("\n")
    text = "\n".join(lines[1:-1])

data = json.loads(text)
with open("dataset.json", "w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"Сгенерировано задач: {len(data)}")
print("Файл dataset.json создан.")