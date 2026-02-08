"""FastAPI application entry-point for Project Aether (Archipelago)."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel

from app.config import settings
from app.db import engine
from app.storage import ensure_bucket, get_minio_client

# Import models so SQLModel metadata registers the tables
from app.models import User, World, Generation  # noqa: F401

from app.routers import generations, worlds, geo, users, realtime


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Run startup / shutdown logic."""
    # Create tables (dev only — use Alembic in production)
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)

    # Ensure MinIO bucket exists
    try:
        minio = get_minio_client()
        ensure_bucket(minio, settings.MINIO_BUCKET)
    except Exception as e:
        print(f"⚠️  MinIO init skipped: {e}")

    yield


app = FastAPI(
    title=settings.APP_NAME,
    version="2.0.0",
    description=(
        "LBS Generative Archipelago System — "
        "WorldLabs-style async 3D scene generation with multiplayer."
    ),
    lifespan=lifespan,
)

# ── CORS ─────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Routers ──────────────────────────────────────
app.include_router(generations.router)
app.include_router(worlds.router)
app.include_router(geo.router)
app.include_router(users.router)
app.include_router(realtime.router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "aether-api"}
