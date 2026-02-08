"""SQLModel / SQLAlchemy data models for Project Aether."""

import enum
import uuid
from datetime import datetime
from typing import Any, Optional

from geoalchemy2 import Geometry
from sqlalchemy import Column, DateTime, Enum, ForeignKey, Text, func
from sqlmodel import Field, SQLModel, Relationship


# ── Enums ────────────────────────────────────────────────────────────────────

class GenerationStatus(str, enum.Enum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


# ── Users ────────────────────────────────────────────────────────────────────

class User(SQLModel, table=True):
    __tablename__ = "users"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    username: str = Field(index=True, unique=True, max_length=64)
    geo_location: Optional[str] = Field(
        default=None,
        sa_column=Column(Geometry("POINT", srid=4326), nullable=True),
    )
    created_at: datetime = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), server_default=func.now()),
    )

    # relationships
    worlds: list["World"] = Relationship(back_populates="owner")


# ── Worlds ───────────────────────────────────────────────────────────────────

class World(SQLModel, table=True):
    __tablename__ = "worlds"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    owner_id: uuid.UUID = Field(
        sa_column_kwargs={"nullable": False},
        foreign_key="users.id",
    )
    name: str = Field(max_length=128)
    description: Optional[str] = Field(default=None, max_length=1024)
    geo_anchor: Optional[str] = Field(
        default=None,
        sa_column=Column(Geometry("POINT", srid=4326), nullable=True),
    )
    current_asset_url: Optional[str] = Field(default=None, max_length=512)
    created_at: datetime = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), server_default=func.now()),
    )
    updated_at: datetime = Field(
        default=None,
        sa_column=Column(
            DateTime(timezone=True),
            server_default=func.now(),
            onupdate=func.now(),
        ),
    )

    # relationships
    owner: Optional[User] = Relationship(back_populates="worlds")
    generations: list["Generation"] = Relationship(back_populates="world")


# ── Generations (WorldLabs‑style async job) ──────────────────────────────────

class Generation(SQLModel, table=True):
    __tablename__ = "generations"

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    world_id: uuid.UUID = Field(foreign_key="worlds.id")
    prompt: str = Field(sa_column=Column(Text, nullable=False))
    style: Optional[str] = Field(default="realistic", max_length=64)
    status: GenerationStatus = Field(
        default=GenerationStatus.PENDING,
        sa_column=Column(
            Enum(GenerationStatus, name="generation_status"),
            nullable=False,
            server_default="PENDING",
        ),
    )
    result_json: Optional[dict[str, Any]] = Field(default=None, sa_type=None)
    error_message: Optional[str] = Field(default=None, max_length=1024)
    created_at: datetime = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), server_default=func.now()),
    )
    finished_at: Optional[datetime] = Field(
        default=None,
        sa_column=Column(DateTime(timezone=True), nullable=True),
    )

    # relationships
    world: Optional[World] = Relationship(back_populates="generations")
