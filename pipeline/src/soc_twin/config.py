"""환경 설정 — DB URL은 .env(DATABASE_URL)에서. 사내 전환 시 이 값만 회사 Postgres로 교체."""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+psycopg://soc:soc@localhost:55433/soc_twin"


settings = Settings()
