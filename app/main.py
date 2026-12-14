import uuid
import time
import json
import logging
from fastapi import FastAPI, HTTPException
from app.config import settings
from app.schemas import (
    PredictRequest, PredictResponse,
    HealthResponse, VersionResponse,
)
from app.model import ModelAdapter

logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
logger = logging.getLogger("product-analytics-api")

app = FastAPI(title="Product Analytics LLM Service", version=settings.APP_VERSION)
model_adapter = ModelAdapter(model_name=settings.MODEL_NAME)

@app.get("/health", response_model=HealthResponse)
def health():
    return {"status": "ok"}

@app.get("/version", response_model=VersionResponse)
def version():
    return {
        "app_version": settings.APP_VERSION,
        "model": settings.MODEL_NAME,
        "prompt_version": settings.PROMPT_VERSION,
    }

@app.post("/predict", response_model=PredictResponse)
def predict(req: PredictRequest):
    # UUID для трассировки запросов в логах
    request_id = str(uuid.uuid4())
    start = time.time()
    try:
        pred = model_adapter.predict(req.text)
        elapsed = time.time() - start
        logger.info(json.dumps({
            "request_id": request_id,
            "status": "ok",
            "duration_sec": round(elapsed, 3),
            "app_version": settings.APP_VERSION,
            "model": settings.MODEL_NAME,
            "prompt_version": settings.PROMPT_VERSION,
            "input_len": len(req.text),
        }, ensure_ascii=False))
        return PredictResponse(
            request_id=request_id,
            category=pred.category,
            urgency=pred.urgency,
            model=settings.MODEL_NAME,
            prompt_version=settings.PROMPT_VERSION,
            app_version=settings.APP_VERSION,
        )
    except Exception as e:
        elapsed = time.time() - start
        logger.error(json.dumps({
            "request_id": request_id,
            "status": "error",
            "error": str(e),
            "duration_sec": round(elapsed, 3),
            "app_version": settings.APP_VERSION,
        }, ensure_ascii=False))
        raise HTTPException(status_code=503, detail="Model backend unavailable")