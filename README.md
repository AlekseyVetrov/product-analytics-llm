# Product Analytics LLM — классификация обращений

## Задача и пользователь
**Пользователь:** продакт-аналитик, разбирающий обращения в поддержку.
**Задача:** по короткому тексту обращения определить категорию проблемы (`billing`, `access`, `bug`, `feature_request`, `other`) и срочность (`high` / `normal`).
**Путь реализации:** А — локальная LLM (`qwen2.5:3b` через Ollama). Всё работает офлайн, без платных API.

## Архитектура
- `eval/eval_set.jsonl` — 15 проверочных кейсов (обычные, пограничные, невалидные).
- `baseline_eval.py` / `candidate_eval.py` — сравнение двух версий промпта на одном наборе.
- `run_experiment.py` — логирование экспериментов в MLflow (`mlflow.db`).
- `pipeline/` — шаги `prepare → evaluate → validate → publish` (Quality Gate на пороге 0.85).
- `run_pipeline.py` — запуск пайплайна одной командой.
- `dags/` (в WSL) — DAG для Airflow (попытка оркестрации, см. ограничения).
- `app/` — FastAPI-сервис (в разработке).

## Требования
- Windows 10/11 с WSL 2 (Ubuntu), 16 ГБ RAM.
- Python 3.14 (в `.venv` на диске D).
- Ollama с моделью `qwen2.5:3b` (скачивается командой `ollama pull qwen2.5:3b`).

## Установка и запуск
```powershell
# 1. Виртуальное окружение
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Зависимости
pip install ollama pydantic tqdm mlflow fastapi uvicorn python-dotenv httpx pytest

# 3. Модель
ollama pull qwen2.5:3b

# 4. Baseline и кандидат
python baseline_eval.py
python candidate_eval.py

# 5. MLflow UI
mlflow ui --backend-store-uri sqlite:///mlflow.db
# открыть http://127.0.0.1:5000

# 6. Пайплайн
python run_pipeline.py