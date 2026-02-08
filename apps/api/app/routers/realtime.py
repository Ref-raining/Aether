"""
WebSocket /ws/worlds/{world_id}/join — Real-time multiplayer via Redis Pub/Sub.
"""

import asyncio
import json
import uuid

import redis.asyncio as aioredis
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.config import settings

router = APIRouter(tags=["realtime"])


class ConnectionManager:
    """Manages WebSocket connections per world, backed by Redis Pub/Sub."""

    def __init__(self):
        self._redis: aioredis.Redis | None = None
        # world_id -> set of websockets
        self._local: dict[str, set[WebSocket]] = {}

    async def _get_redis(self) -> aioredis.Redis:
        if self._redis is None:
            self._redis = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        return self._redis

    def _channel(self, world_id: str) -> str:
        return f"world:{world_id}:presence"

    async def connect(self, world_id: str, ws: WebSocket):
        await ws.accept()
        self._local.setdefault(world_id, set()).add(ws)

    def disconnect(self, world_id: str, ws: WebSocket):
        self._local.get(world_id, set()).discard(ws)

    async def broadcast(self, world_id: str, message: dict):
        """Publish to Redis channel AND echo to local connections."""
        r = await self._get_redis()
        payload = json.dumps(message)
        await r.publish(self._channel(world_id), payload)

        # Also send to all local sockets
        dead: list[WebSocket] = []
        for ws in self._local.get(world_id, set()):
            try:
                await ws.send_text(payload)
            except Exception:
                dead.append(ws)
        for ws in dead:
            self._local[world_id].discard(ws)


manager = ConnectionManager()


@router.websocket("/ws/worlds/{world_id}/join")
async def world_join(websocket: WebSocket, world_id: str):
    """
    Multiplayer presence channel.

    Payload from client:
    {
      "user_id": "...",
      "position": [x, y, z],
      "rotation": [x, y, z, w],
      "action": "idle" | "walk" | "fly"
    }
    """
    await manager.connect(world_id, websocket)
    player_id = str(uuid.uuid4())[:8]
    try:
        # Announce join
        await manager.broadcast(world_id, {
            "type": "player_join",
            "player_id": player_id,
        })

        while True:
            data = await websocket.receive_text()
            msg = json.loads(data)
            msg["player_id"] = player_id
            msg["type"] = "player_update"
            await manager.broadcast(world_id, msg)

    except WebSocketDisconnect:
        manager.disconnect(world_id, websocket)
        await manager.broadcast(world_id, {
            "type": "player_leave",
            "player_id": player_id,
        })
