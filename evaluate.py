import json
import time
from reviewer import review_task

# Загружаем датасет
with open("dataset.json", "r", encoding="utf-8") as f:
    dataset = json.load(f)

print(f"Всего задач в датасете: {len(dataset)}\n")

# Счётчики метрик
total = len(dataset)
correct_silent = 0      # gold-задачи, где модель молчит (верно)
false_positives = 0     # gold-задачи, где модель нашла лишние дефекты
blockers_found = 0      # сырые/противоречивые задачи, где найдены блокёры
blockers_missed = 0     # сырые/противоречивые задачи, где блокёры пропущены

results = []

for i, item in enumerate(dataset):
    task = item["task"]
    task_type = item["type"]
    expected_questions = item.get("expected_questions", 0)
    
    print(f"[{i+1}/{total}] Тип: {task_type} | Задача: {task[:50]}...")
    
    # Вызываем ревьюер
    result = review_task(task)
    
    # Извлекаем данные
    defects = result.get("defects", [])
    status = result.get("status", "unknown")
    blockers = [d for d in defects if d.get("severity") == "blocker"]
    
    # Считаем метрики
    if task_type == "gold":
        # Для gold-задач модель должна молчать
        if len(blockers) == 0:
            correct_silent += 1
            print(f"  ✓ Верно молчит (блокёров: 0)")
        else:
            false_positives += len(blockers)
            print(f"  ✗ Ложные срабатывания (блокёров: {len(blockers)})")
    else:
        # Для raw/contradiction задач должны быть найдены блокёры
        if len(blockers) > 0:
            blockers_found += 1
            print(f"  ✓ Найдены блокёры: {len(blockers)}")
        else:
            blockers_missed += 1
            print(f"  ✗ Блокёры пропущены")
    
    results.append({
        "id": item.get("id", i+1),
        "type": task_type,
        "status": status,
        "defects_count": len(defects),
        "blockers_count": len(blockers),
        "expected_questions": expected_questions
    })
    
    # Пауза между запросами, чтобы не упереться в лимит API
    time.sleep(2)

# Итоговые метрики
gold_tasks = [item for item in dataset if item["type"] == "gold"]
raw_tasks = [item for item in dataset if item["type"] in ["raw", "contradiction"]]

print("\n" + "="*60)
print("ИТОГОВЫЕ МЕТРИКИ")
print("="*60)

# Метрика 1: Blocker Recall (сколько реальных блокёров нашли)
if len(raw_tasks) > 0:
    blocker_recall = blockers_found / len(raw_tasks)
    print(f"\n1. Blocker Recall (полнота): {blocker_recall:.2%}")
    print(f"   Найдено блокёров: {blockers_found} из {len(raw_tasks)} сырых задач")
    print(f"   Пропущено: {blockers_missed}")

# Метрика 2: False Positive Rate (ложные срабатывания на gold)
if len(gold_tasks) > 0:
    fpr = false_positives / len(gold_tasks)
    print(f"\n2. False Positives (ложные срабатывания): {fpr:.2f}")
    print(f"   Лишних блокёров на gold-задачах: {false_positives}")
    print(f"   Верно молчит: {correct_silent} из {len(gold_tasks)}")

# Метрика 3: Noise Ratio (шум)
total_defects = sum(r["defects_count"] for r in results)
total_blockers = sum(r["blockers_count"] for r in results)
if total_blockers > 0:
    noise_ratio = (total_defects - total_blockers) / total_blockers
    print(f"\n3. Noise Ratio (шум): {noise_ratio:.2f}")
    print(f"   Всего дефектов: {total_defects}, из них блокёров: {total_blockers}")
    print(f"   Чем ближе к 0 — тем точнее модель")

# Сохраняем результаты
with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\nРезультаты сохранены в results.json")