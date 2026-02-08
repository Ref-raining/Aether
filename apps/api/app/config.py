"""Application configuration via environment variables."""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # ── Database ──────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://aether:aether_secret@localhost:5432/aether"
    DATABASE_URL_SYNC: str = "postgresql://aether:aether_secret@localhost:5432/aether"

    # ── Redis / Celery ────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"

    # ── MinIO ─────────────────────────────────────
    MINIO_ENDPOINT: str = "localhost:9000"
    MINIO_ACCESS_KEY: str = "aether_minio"
    MINIO_SECRET_KEY: str = "aether_minio_secret"
    MINIO_BUCKET: str = "aether-assets"
    MINIO_PUBLIC_URL: str = "http://localhost:9000"
    MINIO_SECURE: bool = False

    # ── App ───────────────────────────────────────
    APP_NAME: str = "Project Aether (Archipelago)"
    DEBUG: bool = True

    class Config:
        env_file = ".env"


settings = Settings()
