import json
import os
import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.schemas import Prediction
from app.config import settings


class FakeModelAdapter:
    """Заглушка модели для тестов: не вызывает Ollama."""

    def __init__(self, model_name: str = "fake-model"):
        self.model_name = model_name

    def predict(self, text: str) -> Prediction:
        # Простая эвристика для проверки логики API
        lower = text.lower()
        if "списал" in lower or "деньг" in lower or "оплат" in lower:
            return Prediction(category="billing", urgency="high")
        if "вход" in lower or "парол" in lower:
            return Prediction(category="access", urgency="normal")
        return Prediction(category="other", urgency="normal")


@pytest.fixture
def client(monkeypatch):
    """Клиент FastAPI с подменённым адаптером модели."""
    monkeypatch.setattr("app.main.model_adapter", FakeModelAdapter())
    return TestClient(app)


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_version(client):
    resp = client.get("/version")
    assert resp.status_code == 200
    data = resp.json()
    assert data["app_version"] == settings.APP_VERSION
    assert data["model"] == settings.MODEL_NAME
    assert data["prompt_version"] == settings.PROMPT_VERSION


def test_predict_success(client):
    resp = client.post("/predict", json={"text": "Списали деньги дважды за подписку!"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "billing"
    assert data["urgency"] == "high"
    assert data["request_id"]
    assert data["model"] == settings.MODEL_NAME
    assert data["prompt_version"] == settings.PROMPT_VERSION
    assert data["app_version"] == settings.APP_VERSION


def test_predict_access_category(client):
    resp = client.post("/predict", json={"text": "Не могу войти, забыл пароль"})
    assert resp.status_code == 200
    data = resp.json()
    assert data["category"] == "access"
    assert data["urgency"] == "normal"


def test_predict_empty_text(client):
    resp = client.post("/predict", json={"text": ""})
    assert resp.status_code == 422


def test_predict_missing_text(client):
    resp = client.post("/predict", json={})
    assert resp.status_code == 422


def test_predict_too_long_text(client):
    long_text = "а" * (settings.MAX_INPUT_LENGTH + 1)
    resp = client.post("/predict", json={"text": long_text})
    assert resp.status_code == 422


def test_quality_gate_artifact():
    """Проверка, что артефакт eval_results.json существует и accuracy >= порога."""
    path = "artifacts/eval_results.json"
    assert os.path.exists(path), f"Файл {path} не найден"
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    accuracy = data["accuracy"]
    assert accuracy >= settings.QUALITY_GATE_THRESHOLD, (
        f"Accuracy {accuracy} ниже порога {settings.QUALITY_GATE_THRESHOLD}"
    )