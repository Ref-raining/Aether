"""
/v1/worlds — World CRUD & LBS nearby query.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from geoalchemy2.functions import ST_DWithin, ST_Distance, ST_MakePoint, ST_SetSRID
from sqlalchemy import select, func, cast, Float
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import User, World
from app.schemas import WorldCreate, WorldNearby, WorldResponse

router = APIRouter(prefix="/v1/worlds", tags=["worlds"])


@router.post("", response_model=WorldResponse, status_code=201)
async def create_world(
    body: WorldCreate,
    session: AsyncSession = Depends(get_session),
):
    """Create a new World anchored at a geo coordinate."""
    # For demo, pick the first user or create one
    result = await session.execute(select(User).limit(1))
    owner = result.scalar_one_or_none()
    if not owner:
        owner = User(username="demo_user")
        session.add(owner)
        await session.commit()
        await session.refresh(owner)

    geo = None
    if body.lat is not None and body.lon is not None:
        geo = func.ST_SetSRID(func.ST_MakePoint(body.lon, body.lat), 4326)

    world = World(
        id=uuid.uuid4(),
        owner_id=owner.id,
        name=body.name,
        description=body.description,
    )
    session.add(world)
    await session.flush()

    # Set geometry column via raw update if coordinates provided
    if geo is not None:
        from sqlalchemy import update
        await session.execute(
            update(World).where(World.id == world.id).values(geo_anchor=geo)
        )

    await session.commit()
    await session.refresh(world)

    return WorldResponse(
        id=world.id,
        owner_id=world.owner_id,
        name=world.name,
        description=world.description,
        lat=body.lat,
        lon=body.lon,
        current_asset_url=world.current_asset_url,
        created_at=world.created_at,
    )


@router.get("/{world_id}", response_model=WorldResponse)
async def get_world(
    world_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    world = await session.get(World, world_id)
    if not world:
        raise HTTPException(404, "World not found")
    return WorldResponse(
        id=world.id,
        owner_id=world.owner_id,
        name=world.name,
        description=world.description,
        current_asset_url=world.current_asset_url,
        created_at=world.created_at,
    )


@router.get("/nearby", response_model=list[WorldNearby])
async def get_nearby_worlds(
    lat: float = Query(..., ge=-90, le=90),
    lon: float = Query(..., ge=-180, le=180),
    radius: float = Query(5000, description="Search radius in meters"),
    session: AsyncSession = Depends(get_session),
):
    """PostGIS spatial query — find worlds within `radius` meters."""
    point = func.ST_SetSRID(func.ST_MakePoint(lon, lat), 4326)
    geography_point = func.ST_Geography(point)
    geography_anchor = func.ST_Geography(World.geo_anchor)

    stmt = (
        select(
            World,
            cast(
                func.ST_Distance(geography_anchor, geography_point),
                Float,
            ).label("distance_m"),
        )
        .where(World.geo_anchor.isnot(None))
        .where(
            func.ST_DWithin(geography_anchor, geography_point, radius)
        )
        .order_by("distance_m")
        .limit(50)
    )
    results = await session.execute(stmt)

    items: list[WorldNearby] = []
    for world, dist in results:
        # Extract lat/lon from geometry
        x = await session.execute(select(func.ST_X(world.geo_anchor)))
        y = await session.execute(select(func.ST_Y(world.geo_anchor)))
        items.append(
            WorldNearby(
                id=world.id,
                name=world.name,
                description=world.description,
                lon=x.scalar(),
                lat=y.scalar(),
                distance_m=round(dist, 2),
                current_asset_url=world.current_asset_url,
            )
        )
    return items
