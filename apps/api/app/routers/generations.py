"""
/v1/generations — WorldLabs-style async generation endpoints.

Flow: POST → Celery task → poll GET → retrieve result / assets.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.celery_app import celery
from app.config import settings
from app.db import get_session
from app.models import Generation, GenerationStatus, World
from app.schemas import GenerationCreate, GenerationResponse

router = APIRouter(prefix="/v1/generations", tags=["generations"])


@router.post("", response_model=GenerationResponse, status_code=202)
async def create_generation(
    body: GenerationCreate,
    session: AsyncSession = Depends(get_session),
):
    """Submit a new scene-generation job (async, WorldLabs pattern)."""
    # Verify world exists
    world = await session.get(World, body.world_id)
    if not world:
        raise HTTPException(404, "World not found")

    gen = Generation(
        id=uuid.uuid4(),
        world_id=body.world_id,
        prompt=body.prompt,
        style=body.style,
        status=GenerationStatus.PENDING,
    )
    session.add(gen)
    await session.commit()
    await session.refresh(gen)

    # Dispatch Celery task
    celery.send_task(
        "worker.tasks.generate_scene",
        kwargs={
            "generation_id": str(gen.id),
            "prompt": body.prompt,
            "style": body.style,
            "modifications": body.modifications,
        },
        queue="generation",
    )

    return GenerationResponse(
        id=gen.id,
        world_id=gen.world_id,
        prompt=gen.prompt,
        style=gen.style,
        status=gen.status.value,
        created_at=gen.created_at,
    )


@router.get("/{generation_id}", response_model=GenerationResponse)
async def get_generation(
    generation_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    """Poll a generation job's status. Returns scene_structure when COMPLETED."""
    gen = await session.get(Generation, generation_id)
    if not gen:
        raise HTTPException(404, "Generation not found")

    return GenerationResponse(
        id=gen.id,
        world_id=gen.world_id,
        prompt=gen.prompt,
        style=gen.style,
        status=gen.status.value,
        result_json=gen.result_json,
        error_message=gen.error_message,
        created_at=gen.created_at,
        finished_at=gen.finished_at,
    )


@router.get("/{generation_id}/assets")
async def get_generation_assets(
    generation_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    """Redirect to the MinIO URL for the generated GLB/GLTF asset."""
    gen = await session.get(Generation, generation_id)
    if not gen:
        raise HTTPException(404, "Generation not found")
    if gen.status != GenerationStatus.COMPLETED:
        raise HTTPException(409, f"Generation is {gen.status.value}, not yet COMPLETED")

    # Build MinIO asset URL
    asset_url = (
        f"{settings.MINIO_PUBLIC_URL}/{settings.MINIO_BUCKET}"
        f"/generations/{generation_id}/scene.json"
    )
    return RedirectResponse(url=asset_url, status_code=302)
