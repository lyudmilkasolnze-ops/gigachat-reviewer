# AI-ревьюер постановок задач

Анализирует постановки задач и находит критические пробелы (блокёры) для команды разработки.

## Метрики (датасет 50 задач)
- Blocker Recall: 86.67% (цель >80%)
- False Positives: 0.00 (цель <0.1) — ревьюер не придирается к полным постановкам
- Noise Ratio: 0.10 (цель <1)

## Методология оценки

### Формулы метрик

**Blocker Recall (полнота)** — доля реальных блокёров, которые модель нашла:
`Recall = TP / (TP + FN)`
где TP — найденные блокёры в сырых задачах, FN — пропущенные блокёры.

**Precision (точность)** — доля найденных блокёров, которые действительно являются блокёрами:
`Precision = TP / (TP + FP)`
где FP — ложные срабатывания на gold-задачах.

**F1-score** — гармоническое среднее Recall и Precision:
`F1 = 2 × (Precision × Recall) / (Precision + Recall)`

**False Positives** — среднее число ложных блокёров на одну gold-задачу:
`FPR = FP / N_gold`

**Доля ошибочно признанных готовыми (FNR gold)** — доля gold-задач, где модель ошибочно поставила статус «готово к разработке»:
`FNR_gold = FN_gold / N_gold`

**Noise Ratio** — отношение незначительных дефектов к блокёрам:
`Noise = (Всего дефектов − Блокёров) / Блокёров`

## Запуск
1. Python 3.10+
2. pip install -r requirements.txt
3. Создать .env: GIGACHAT_KEY=ваш_ключ, GIGACHAT_SCOPE=GIGACHAT_API_PERS
4. streamlit run app.py

## Структура проекта
- defect_matrix.csv — матрица дефектов с критичностью
- dataset.json — тестовый датасет (50 задач)
- prompts.py — промпт для AI-ревьюера
- reviewer.py — логика анализа
- evaluate.py — расчёт метрик
- results.json — результаты прогона
- app.py — Streamlit-интерфейс

## Репозитории
- GitHub: https://github.com/lyudmilkasolnze-ops/gigachat-reviewer
- GitVerse: https://gitverse.ru/Edisonmi/gigachat-reviewer