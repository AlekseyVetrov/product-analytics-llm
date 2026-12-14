import os
import json

def prepare():
    print("--- Шаг 1: PREPARE ---")
    eval_file = "eval/eval_set.jsonl"
    if not os.path.exists(eval_file):
        raise FileNotFoundError(f"Не найден файл с тестами: {eval_file}")
    
    with open(eval_file, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    print(f"Найдено {len(lines)} тестовых кейсов.")
    
    os.makedirs("artifacts", exist_ok=True)
    
    # Сохраняем метаданные о подготовке
    with open("artifacts/prepare_meta.json", "w", encoding="utf-8") as f:
        json.dump({"eval_size": len(lines), "status": "ready"}, f)
    print("Шаг prepare успешно завершен.")

if __name__ == "__main__":
    prepare()