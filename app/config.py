import os
from functools import lru_cache
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = Field("Hepatitis Survival API", env="APP_NAME")
    description: str = Field(
        "API FastAPI pour prédire la survie/décès pour des patients atteints d'hépatite.",
        env="APP_DESCRIPTION",
    )
    version: str = Field("0.1.0", env="APP_VERSION")
    model_path: str = Field("app/models/inference_model.joblib", env="MODEL_PATH")
    database_url: str = Field("sqlite:///app/db/predictions.db", env="DATABASE_URL")
    allowed_origins: List[str] = Field(
        default_factory=lambda: ["http://localhost:3000", "http://localhost:8000", "*"],
        env="ALLOWED_ORIGINS",
    )
    log_level: str = Field("INFO", env="LOG_LEVEL")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
