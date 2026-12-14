import json
import ollama
from pydantic import BaseModel, ValidationError
from typing import Literal
from tqdm import tqdm

# 1. Строгая схема ответа от модели
class Prediction(BaseModel):
    category: Literal["billing", "access", "bug", "feature_request", "other"]
    urgency: Literal["high", "normal"]

# 2. Простой промпт для Baseline (без примеров)
SYSTEM_PROMPT = """Ты — аналитик поддержки. Твоя задача — классифицировать обращение пользователя.
Выбери ОДНУ категорию из списка: billing (оплата, деньги), access (вход, пароли), bug (ошибки), feature_request (новые функции), other (все остальное).
Выбери срочность: high (деньги, блокировка) или normal (остальное).
Отвечай СТРОГО в формате JSON."""

def evaluate_baseline():
    # Загружаем тестовые кейсы
    with open("eval/eval_set.jsonl", "r", encoding="utf-8") as f:
        test_cases = [json.loads(line) for line in f]
    
    correct_category = 0
    total_valid = 0
    results = []

    print("Запускаем Baseline оценку...")
    for case in tqdm(test_cases):
        # Пропускаем пустые строки (невалидный ввод)
        if not case["input"].strip():
            continue
        total_valid += 1
        
        try:
            # Запрос к локальной модели Ollama
            response = ollama.chat(
                model='qwen2.5:3b',
                messages=[
                    {'role': 'system', 'content': SYSTEM_PROMPT},
                    {'role': 'user', 'content': case["input"]}
                ],
                format=Prediction.model_json_schema(), # Заставляем вернуть JSON по схеме
                options={'temperature': 0}             # Температура 0 для стабильности
            )
            
            # Валидация ответа
            pred = Prediction.model_validate_json(response['message']['content'])
            is_correct = (pred.category == case["expected_category"])
            
            if is_correct:
                correct_category += 1
                
            results.append({
                "id": case["id"], 
                "input": case["input"], 
                "expected": case["expected_category"], 
                "predicted": pred.category, 
                "correct": is_correct
            })
            
        except Exception as e:
            # Если модель вернула бред, который не прошел валидацию
            results.append({
                "id": case["id"], 
                "input": case["input"], 
                "expected": case["expected_category"], 
                "predicted": "ERROR", 
                "correct": False
            })

    # Считаем точность
    accuracy = correct_category / total_valid if total_valid else 0
    print(f"\n--- Результаты Baseline ---")
    print(f"Accuracy: {accuracy:.2f} ({correct_category}/{total_valid})")
    
    # Сохраняем результаты в файл
    with open("baseline_results.json", "w", encoding="utf-8") as f:
        json.dump({"accuracy": accuracy, "details": results}, f, ensure_ascii=False, indent=2)

if __name__ == "__main__":
    evaluate_baseline()