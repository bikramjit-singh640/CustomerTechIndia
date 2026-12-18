"""Centralised environment-aware configuration for the platform."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent


@dataclass(frozen=True)
class Settings:
    """Application settings loaded from environment variables with safe defaults."""

    app_name: str = os.getenv("APP_NAME", "CustomerTech Retention Platform")
    app_env: str = os.getenv("APP_ENV", "development")
    app_host: str = os.getenv("APP_HOST", "0.0.0.0")
    app_port: int = int(os.getenv("PORT", os.getenv("APP_PORT", "8000")))
    log_level: str = os.getenv("LOG_LEVEL", "INFO")

    data_path: Path = Path(os.getenv("DATA_PATH", str(BASE_DIR / "data" / "customertech_churn.csv")))
    model_path: Path = Path(os.getenv("MODEL_PATH", str(BASE_DIR / "models" / "churn_model.joblib")))
    db_path: Path = Path(os.getenv("DB_PATH", str(BASE_DIR / "data" / "retention.db")))
    outputs_dir: Path = Path(os.getenv("OUTPUTS_DIR", str(BASE_DIR / "outputs")))

    high_risk_threshold: float = float(os.getenv("CHURN_HIGH_RISK_THRESHOLD", "0.65"))
    medium_risk_threshold: float = float(os.getenv("CHURN_MEDIUM_RISK_THRESHOLD", "0.35"))
    api_auth_secret: str = os.getenv("API_AUTH_SECRET", "dev-local-placeholder")


settings = Settings()
