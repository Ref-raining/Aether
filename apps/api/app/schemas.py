"""Pydantic schemas for request / response payloads."""

import uuid
from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


# ── Generation ───────────────────────────────────────────────────────────────

class GenerationCreate(BaseModel):
    """POST /v1/generations body."""
    world_id: uuid.UUID
    prompt: str = Field(..., min_length=1, max_length=2048)
    style: str = Field(default="realistic", max_length=64)
    modifications: Optional[dict[str, Any]] = None


class GenerationResponse(BaseModel):
    """Returned after creating or polling a generation."""
    id: uuid.UUID
    world_id: uuid.UUID
    prompt: str
    style: str
    status: str
    result_json: Optional[dict[str, Any]] = None
    error_message: Optional[str] = None
    created_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None


# ── World ────────────────────────────────────────────────────────────────────

class WorldCreate(BaseModel):
    name: str = Field(..., max_length=128)
    description: Optional[str] = Field(default=None, max_length=1024)
    lat: Optional[float] = None
    lon: Optional[float] = None


class WorldResponse(BaseModel):
    id: uuid.UUID
    owner_id: uuid.UUID
    name: str
    description: Optional[str] = None
    lat: Optional[float] = None
    lon: Optional[float] = None
    current_asset_url: Optional[str] = None
    created_at: Optional[datetime] = None


class WorldNearby(BaseModel):
    id: uuid.UUID
    name: str
    description: Optional[str] = None
    lat: float
    lon: float
    distance_m: float
    current_asset_url: Optional[str] = None


# ── User ─────────────────────────────────────────────────────────────────────

class UserCreate(BaseModel):
    username: str = Field(..., min_length=2, max_length=64)


class UserResponse(BaseModel):
    id: uuid.UUID
    username: str
    created_at: Optional[datetime] = None


# ── Geo ──────────────────────────────────────────────────────────────────────

class GeoLocateResponse(BaseModel):
    ip: str
    lat: float
    lon: float
    city: Optional[str] = None
    country: Optional[str] = None
