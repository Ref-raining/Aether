"""
/v1/users — Basic user management.
"""

import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import User
from app.schemas import UserCreate, UserResponse

router = APIRouter(prefix="/v1/users", tags=["users"])


@router.post("", response_model=UserResponse, status_code=201)
async def create_user(
    body: UserCreate,
    session: AsyncSession = Depends(get_session),
):
    user = User(id=uuid.uuid4(), username=body.username)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return UserResponse(id=user.id, username=user.username, created_at=user.created_at)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: uuid.UUID,
    session: AsyncSession = Depends(get_session),
):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(404, "User not found")
    return UserResponse(id=user.id, username=user.username, created_at=user.created_at)
