import json
import random

with open("dataset.json", "r", encoding="utf-8") as f:
    dataset = json.load(f)

random.seed(42)

# Группируем по типам
by_type = {"raw": [], "gold": [], "contradiction": []}
for item in dataset:
    by_type[item["type"]].append(item)

# В каждой группе перемешиваем и берём 80% в train, 20% в test
train_dataset = []
test_dataset = []

for task_type, items in by_type.items():
    random.shuffle(items)
    split_idx = int(len(items) * 0.8)
    train_dataset.extend(items[:split_idx])
    test_dataset.extend(items[split_idx:])
    print(f"  {task_type}: train={len(items[:split_idx])}, test={len(items[split_idx:])}")

# Перемешиваем финальные выборки
random.shuffle(train_dataset)
random.shuffle(test_dataset)

# Перенумеровываем id
for i, item in enumerate(train_dataset):
    item["id"] = i + 1
for i, item in enumerate(test_dataset):
    item["id"] = i + 1

with open("dataset_train.json", "w", encoding="utf-8") as f:
    json.dump(train_dataset, f, ensure_ascii=False, indent=2)

with open("dataset_test.json", "w", encoding="utf-8") as f:
    json.dump(test_dataset, f, ensure_ascii=False, indent=2)

print(f"\n✅ Стратифицированное разделение:")
print(f"   Train: {len(train_dataset)} задач")
print(f"   Test: {len(test_dataset)} задач")

# Проверяем распределение
train_types = {}
test_types = {}
for item in train_dataset:
    t = item["type"]
    train_types[t] = train_types.get(t, 0) + 1
for item in test_dataset:
    t = item["type"]
    test_types[t] = test_types.get(t, 0) + 1

print(f"\nTrain типы: {train_types}")
print(f"Test типы: {test_types}")