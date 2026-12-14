from typing import Literal
from pydantic import BaseModel, Field

Category = Literal["billing", "access", "bug", "feature_request", "other"]
Urgency = Literal["high", "normal"]

class PredictRequest(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000, description="Текст обращения пользователя")

class PredictResponse(BaseModel):
    request_id: str
    category: Category
    urgency: Urgency
    model: str
    prompt_version: str
    app_version: str

class HealthResponse(BaseModel):
    status: str

class VersionResponse(BaseModel):
    app_version: str
    model: str
    prompt_version: str

class Prediction(BaseModel):
    """Внутренняя схема ответа модели."""
    category: Category
    urgency: Urgency