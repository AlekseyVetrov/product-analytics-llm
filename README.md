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
```

### 2. Модель
```powershell
ollama pull qwen2.5:3b
```

### 3. Baseline и кандидат
```powershell
python baseline_eval.py
python candidate_eval.py
```

### 4. MLflow
```powershell
python run_experiment.py --version baseline
python run_experiment.py --version candidate
mlflow ui --backend-store-uri sqlite:///mlflow.db
# открыть http://127.0.0.1:5000
```

### 5. Пайплайн
```powershell
python run_pipeline.py
```
Порог Quality Gate: 0.85. При 0.99 пайплайн блокируется (проверено).

### 6. Сервис (FastAPI)
```powershell
uvicorn app.main:app --reload --port 8000
# http://localhost:8000/docs
```

### 7. Тесты
```powershell
pytest tests/test_api.py -v
```

### 8. Docker
```powershell
docker build -t product-analytics-llm:1.0.0 .
docker run -d -p 8000:8000 -e USE_FAKE_MODEL=1 --name pa-llm product-analytics-llm:1.0.0
curl.exe http://localhost:8000/health
curl.exe -X POST http://localhost:8000/predict -H "Content-Type: application/json" -d '{\"text\": \"Списали деньги дважды\"}'
docker stop pa-llm && docker rm pa-llm
```

### 9. Airflow (Docker)
```powershell
cd airflow-docker
docker compose up -d
# UI: http://localhost:8081
# логин admin, пароль:
docker compose exec airflow-apiserver cat /opt/airflow/simple_auth_manager_passwords.json.generated
```
DAG `docker_demo_pipeline` — 4 задачи (`prepare → evaluate → validate → publish`), успешный запуск проверен.

## Результаты оценки
| Версия | Accuracy | Комментарий |
|---|---|---|
| Baseline | 0.86 (12/14) | простой промпт |
| Candidate | 0.93 (13/14) | few-shot + защита от инъекций |

**Порог Quality Gate:** 0.85 (обоснование: для 3B-модели и 5 категорий это реалистичный минимум; ниже — версия не выпускается).

## Rollback
- К предыдущему образу: `docker run -p 8000:8000 -e USE_FAKE_MODEL=1 product-analytics-llm:<prev_tag>`
- К предыдущему коммиту: `git checkout <prev_commit>`
- После отката — повторить smoke-test (`/health`, `/predict`).

## CI
Workflow: `.github/workflows/ci.yml`. Запускается на push в `main`. Шаги: установка зависимостей → `pytest tests/test_api.py -v` → quality gate (accuracy ≥ 0.85).  
Ссылка: https://github.com/AlekseyVetrov/product-analytics-llm/actions

## Известные ограничения
- **Airflow в WSL:** локальный запуск Airflow в WSL 2 сталкивался с ошибками `forkserver`/`locking protocol` (SQLite). Решение: Airflow в Docker (PostgreSQL + LocalExecutor) — работает стабильно.
- **Демо-DAG в Docker:** использует `echo`-команды, а не реальный пайплайн с Ollama (Ollama недоступен из контейнера без сетевых настроек). Реальный пайплайн проверен через `run_pipeline.py`.
- **BOM в JSONL:** файл `eval_set.jsonl` сохранён в UTF-8 без BOM, иначе `json.loads` падает с `Unexpected UTF-8 BOM`.
- **Ограничение модели:** 3B-модель путает `billing` и `other` на кейсах без явных денежных терминов.

## Структура репозитория
```
product-analytics-llm/
├── .github/workflows/ci.yml
├── airflow-docker/
│   ├── docker-compose.yaml
│   ├── .gitignore
│   └── dags/docker_demo_dag.py
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── schemas.py
│   ├── model.py
│   └── main.py
├── artifacts/
├── eval/eval_set.jsonl
├── pipeline/
│   ├── prepare.py
│   ├── evaluate.py
│   ├── validate.py
│   └── publish.py
├── tests/test_api.py
├── baseline_eval.py
├── candidate_eval.py
├── run_experiment.py
├── run_pipeline.py
├── Dockerfile
├── .dockerignore
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── README.md
└── project_passport.md
```
