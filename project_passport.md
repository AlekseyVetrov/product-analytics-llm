# Паспорт проекта

## 1. Задача и пользователь
Классификация обращений в поддержку (5 категорий + срочность). Пользователь — продакт-аналитик. Путь А (локальная LLM).

## 2. Воспроизводимость
- **Код:** https://github.com/AlekseyVetrov/product-analytics-llm, ветка `main`.
- **Окружение:** Python 3.14 (локально), Python 3.12 (Docker); Ollama 0.40.22; модель `qwen2.5:3b` (1.9 ГБ).
- **Данные/eval:** `eval/eval_set.jsonl` (15 кейсов, UTF-8 без BOM).
- **Модель:** `qwen2.5:3b` (локальный файл через Ollama, источник — ollama.com).
- **Промпт:** baseline (простой) и candidate (few-shot + правила безопасности), зафиксированы в `run_experiment.py`.

## 3. Метрики и ошибки
- **Главная метрика:** accuracy по категории.
- **Порог:** 0.85.
- **Baseline:** 0.86 (12/14). **Candidate:** 0.93 (13/14).
- **Разбор ошибок:** модель путает `billing` и `other` на кейсах без явных денежных терминов; на кейсе с prompt injection кандидат корректно относит к `other`.

## 4. MLflow
- Experiment: `product-analytics-llm`.
- Runs: `baseline_run` (accuracy 0.86), `candidate_run` (accuracy 0.93).
- Артефакты: промпты и `*_results.json`.
- Зарегистрированная версия модели: `ProductAnalyticsLLM` (через UI MLflow).

## 5. Pipeline и Airflow
- **Pipeline:** шаги `prepare → evaluate → validate → publish`, запуск `python run_pipeline.py`.
- **Quality Gate:** порог 0.85 (при 0.99 пайплайн блокируется — проверено).
- **Airflow (Docker):** официальный образ `apache/airflow:3.0.4` + PostgreSQL 16 + LocalExecutor.
  - DAG: `docker_demo_pipeline` (4 задачи: `prepare → evaluate → validate → publish`, `echo`-команды).
  - Успешный запуск: Latest Run `2026-12-14 17:51:39`, все 4 задачи — зелёные.
  - UI: `http://localhost:8081` (порт 8081, т.к. 8080 занят локальным Airflow).
  - Пароль: SimpleAuthManager, генерируется автоматически (файл `simple_auth_manager_passwords.json.generated`).
  - Запуск: `cd airflow-docker && docker compose up -d`.
  - **Ограничение:** реальный пайплайн с Ollama/MLflow в контейнер не монтировался; демо-DAG доказывает работоспособность оркестрации.

## 6. Сервис, Docker, CI
- **FastAPI:** `POST /predict`, `GET /health`, `GET /version`.
- **Docker:** образ `product-analytics-llm:1.0.0`; сборка `docker build -t product-analytics-llm:1.0.0 .`; запуск с `USE_FAKE_MODEL=1` для smoke-test без Ollama.
- **Smoke-test:** `/health` → `{"status":"ok"}`; `/predict` → `{"category":"billing","urgency":"high"}`.
- **Тесты:** `tests/test_api.py` (8 тестов, подмена модели через `monkeypatch`).
- **CI:** GitHub Actions (`.github/workflows/ci.yml`), workflow `CI` — зелёный (pytest + quality gate).

## 7. Мониторинг, стоимость, безопасность
- Логи содержат `request_id`, версию, время ответа.
- Стоимость: 0 (локальная модель), ресурсы — ~4–5 ГБ RAM.
- Безопасность: тест на prompt injection включён в eval (кейс №15); лимит длины входа (2000 символов); ключей в репозитории нет.
- **Rollback:** вернуться к предыдущему тегу образа (`docker run product-analytics-llm:<prev_tag>`) или к предыдущему коммиту (`git checkout <prev_commit>`), затем повторить smoke-test.

## 8. Ограничения
- Airflow в WSL требует доработки (см. README); рабочее решение — Airflow в Docker.
- Качество 3B-модели ограничено; для продакшена нужна 7B+ и больше данных.