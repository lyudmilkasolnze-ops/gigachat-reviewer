import json
import sys
import time
from reviewer import review_task

# Загружаем датасет
dataset_file = sys.argv[1] if len(sys.argv) > 1 else "dataset.json"

with open(dataset_file, "r", encoding="utf-8") as f:
    dataset = json.load(f)

print(f"Используемый датасет: {dataset_file}")
print(f"Всего задач в датасете: {len(dataset)}\n")

# Счётчики
total = len(dataset)
correct_silent = 0
false_positives = 0
blockers_found = 0
blockers_missed = 0

true_positive_defects = 0
false_positive_defects = 0
false_negative_gold = 0

results = []

for i, item in enumerate(dataset):
    task = item["task"]
    task_type = item["type"]
    expected_questions = item.get("expected_questions", 0)
    expected_defects = item.get("defects", [])

    print(f"[{i+1}/{total}] Тип: {task_type} | Задача: {task[:50]}...")

    result = review_task(task)
    defects = result.get("defects", [])
    status = result.get("status", "unknown")
    blockers = [d for d in defects if d.get("severity") == "blocker"]

    if task_type == "gold":
        if len(blockers) == 0:
            correct_silent += 1
            print(f"  ✓ Верно молчит (блокёров: 0)")
        else:
            false_positives += len(blockers)
            false_positive_defects += len(blockers)
            print(f"  ✗ Ложные срабатывания (блокёров: {len(blockers)})")

        if expected_questions > 0 and len(blockers) == 0:
            false_negative_gold += 1

    elif task_type in ["raw", "contradiction", "gold_with_contradiction"]:
        if len(blockers) > 0:
            blockers_found += 1
            true_positive_defects += len(blockers)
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

    time.sleep(2)

# Итоговые метрики
gold_tasks = [item for item in dataset if item["type"] == "gold"]
raw_tasks = [item for item in dataset if item["type"] in ["raw", "contradiction", "gold_with_contradiction"]]

print("\n" + "="*60)
print("ИТОГОВЫЕ МЕТРИКИ")
print("="*60)

# 1. Blocker Recall (полнота)
blocker_recall = blockers_found / len(raw_tasks) if len(raw_tasks) > 0 else 0
print(f"\n1. Blocker Recall (полнота): {blocker_recall:.2%}")
print(f"   Найдено блокёров: {blockers_found} из {len(raw_tasks)} задач с блокёрами")
print(f"   Формула: TP / (TP + FN) = {blockers_found} / ({blockers_found} + {blockers_missed})")

# 2. False Positive Rate на уровне задач
fpr_tasks = false_positives / len(gold_tasks) if len(gold_tasks) > 0 else 0
print(f"\n2. False Positives (на gold-задачах): {fpr_tasks:.2f}")
print(f"   Лишних блокёров: {false_positives} на {len(gold_tasks)} gold-задачах")

# 3. Precision (точность)
total_found_blockers = blockers_found + false_positives
precision = blockers_found / total_found_blockers if total_found_blockers > 0 else 0
print(f"\n3. Precision (точность): {precision:.2%}")
print(f"   Формула: TP / (TP + FP) = {blockers_found} / ({blockers_found} + {false_positives})")

# 4. F1-score
f1 = 2 * (precision * blocker_recall) / (precision + blocker_recall) if (precision + blocker_recall) > 0 else 0
print(f"\n4. F1-score: {f1:.2%}")
print(f"   Формула: 2 × (Precision × Recall) / (Precision + Recall)")

# 5. Доля ошибочно признанных готовыми (FNR для gold)
fnr_gold = false_negative_gold / len(gold_tasks) if len(gold_tasks) > 0 else 0
print(f"\n5. Доля ошибочно признанных готовыми (FNR gold): {fnr_gold:.2%}")
print(f"   Gold-задач с ожидаемыми вопросами, где модель молчит: {false_negative_gold} из {len(gold_tasks)}")

# 6. Noise Ratio
total_defects = sum(r["defects_count"] for r in results)
total_blockers = sum(r["blockers_count"] for r in results)
noise_ratio = (total_defects - total_blockers) / total_blockers if total_blockers > 0 else 0
print(f"\n6. Noise Ratio (шум): {noise_ratio:.2f}")
print(f"   Всего дефектов: {total_defects}, из них блокёров: {total_blockers}")

with open("results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print(f"\nРезультаты сохранены в results.json")