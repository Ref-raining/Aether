"""Celery application instance shared by the API (for sending tasks)."""

from celery import Celery

from app.config import settings

celery = Celery(
    "aether",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    # Route generation tasks to the worker queue
    task_routes={
        "worker.tasks.generate_scene": {"queue": "generation"},
    },
)
