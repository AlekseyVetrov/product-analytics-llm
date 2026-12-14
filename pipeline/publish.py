import json
import datetime

def publish():
    print("--- Шаг 4: PUBLISH ---")
    
    with open("artifacts/eval_results.json", "r", encoding="utf-8") as f:
        data = json.load(f)
        
    publish_info = {
        "status": "published",
        "timestamp": datetime.datetime.now().isoformat(),
        "accuracy": data["accuracy"],
        "model": "qwen2.5:3b"
    }
    
    with open("artifacts/published_model.json", "w", encoding="utf-8") as f:
        json.dump(publish_info, f, indent=2)
        
    print("УСПЕХ: Модель опубликована. Файл artifacts/published_model.json создан.")

if __name__ == "__main__":
    publish()