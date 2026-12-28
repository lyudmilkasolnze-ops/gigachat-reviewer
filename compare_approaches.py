import json
import time
from reviewer import review_task
from prompts import PROMPT_A, PROMPT_B, PROMPT_C

# Загружаем тестовый датасет
with open("dataset_test.json", "r", encoding="utf-8") as f:
    dataset = json.load(f)

approaches = {
    "A (One-Prompt)": PROMPT_A,
    "B (Chain-of-Thought)": PROMPT_B,
    "C (Few-Shot)": PROMPT_C
}

print(f"Запуск сравнения на {len(dataset)} задачах из dataset_test.json...\n")

for name, prompt in approaches.items():
    print(f"--- Подход {name} ---")
    blockers_found = 0
    false_positives = 0
    total_raw = 0
    total_gold = 0

    for item in dataset:
        task_type = item["type"]
        # Для gold_with_contradiction считаем как сырую (должна найти блокёр)
        if task_type in ["raw", "contradiction", "gold_with_contradiction"]:
            total_raw += 1
        elif task_type == "gold":
            total_gold += 1

        result = review_task(item["task"], prompt)
        defects = result.get("defects", [])
        blockers = [d for d in defects if d.get("severity") == "blocker"]

        if task_type in ["raw", "contradiction", "gold_with_contradiction"]:
            if len(blockers) > 0:
                blockers_found += 1
        elif task_type == "gold":
            if len(blockers) > 0:
                false_positives += 1
        
        time.sleep(1) # Небольшая задержка

    recall = blockers_found / total_raw if total_raw > 0 else 0
    fpr = false_positives / total_gold if total_gold > 0 else 0
    print(f"  Recall: {recall:.2%} ({blockers_found}/{total_raw})")
    print(f"  False Positives: {fpr:.2f} ({false_positives}/{total_gold})\n")

print("✅ Сравнение завершено.")