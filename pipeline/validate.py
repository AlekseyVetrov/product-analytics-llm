import json
import sys

def validate():
    print("--- Шаг 3: VALIDATE (Quality Gate) ---")
    # Порог 0.85 выбран эмпирически: для 3B-модели и 5 категорий
    # это реалистичный минимум; ниже — версия не выпускается.
    THRESHOLD = 0.85
    
    with open("artifacts/eval_results.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        
    accuracy = data["accuracy"]
    print(f"Проверяем порог: Accuracy = {accuracy:.2f} (Требуется >= {THRESHOLD})")
    
    if accuracy < THRESHOLD:
        print(f"ОШИБКА: Качество модели {accuracy:.2f} ниже порога {THRESHOLD}!")
        print("Пайплайн остановлен. Выпуск версии заблокирован.")
        sys.exit(1) # Возвращаем код ошибки, чтобы пайплайн упал
        
    print("Quality Gate пройден. Модель готова к публикации.")

if __name__ == "__main__":
    validate()