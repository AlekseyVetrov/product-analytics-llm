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
- `app/` — FastAPI-сервис (`POST /predict`, `GET /health`, `GET /version`).
- `tests/test_api.py` — 8 тестов с подменой модели (без Ollama).
- `Dockerfile` — сборка образа сервиса.
- `airflow-docker/` — Airflow 3.0.4 + PostgreSQL 16 + LocalExecutor в Docker, демо-DAG.
- `.github/workflows/ci.yml` — CI: тесты + quality gate.

## Требования
- Windows 10/11 с WSL 2 (Ubuntu), 16 ГБ RAM.
- Python 3.14 (в `.venv` на диске D).
- Ollama с моделью `qwen2.5:3b` (`ollama pull qwen2.5:3b`).
- Docker Desktop (для контейнера и Airflow в Docker).

## Установка и запуск

### 1. Виртуальное окружение и зависимости
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt