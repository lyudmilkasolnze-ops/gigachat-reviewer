# AI-ревьюер постановок задач для Яндекс.Карт

Анализирует постановки задач и находит критические пробелы (блокёры).

## Метрики (датасет 50 задач)
- Blocker Recall: 86.67% (цель >80%)
- False Positives: 0.00 (цель <0.1) — ревьюер не придирается к полным постановкам
- Noise Ratio: 0.10 (цель <1)

## Запуск
1. Python 3.10+
2. pip install -r requirements.txt
3. Создать .env: GIGACHAT_KEY=ваш_ключ, GIGACHAT_SCOPE=GIGACHAT_API_PERS
4. streamlit run app.py