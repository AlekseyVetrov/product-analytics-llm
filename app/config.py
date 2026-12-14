import os

class Settings:
    """Настройки сервиса, читаются из переменных окружения."""
    MODEL_NAME: str = os.getenv("MODEL_NAME", "qwen2.5:3b")
    PROMPT_VERSION: str = os.getenv("PROMPT_VERSION", "v2_few_shot")
    APP_VERSION: str = os.getenv("APP_VERSION", "1.0.0")
    QUALITY_GATE_THRESHOLD: float = float(os.getenv("QUALITY_GATE_THRESHOLD", "0.85"))
    MAX_INPUT_LENGTH: int = int(os.getenv("MAX_INPUT_LENGTH", "2000"))

settings = Settings()