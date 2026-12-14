FROM python:3.12-slim

WORKDIR /app

# Копируем зависимости отдельно для кэширования
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем код приложения и артефакты
COPY app ./app
COPY artifacts ./artifacts

# Переменные окружения по умолчанию
ENV APP_VERSION=1.0.0 \
    MODEL_NAME=qwen2.5:3b \
    PROMPT_VERSION=v2_few_shot \
    QUALITY_GATE_THRESHOLD=0.85 \
    USE_FAKE_MODEL=0

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]