"""
Celery tasks — simulates WorldLabs AI scene generation.

Flow:
  1. Receive prompt + generation_id
  2. Update DB status → PROCESSING
  3. Sleep 3s (simulate AI inference)
  4. Build scene JSON from templates
  5. Upload scene JSON to MinIO
  6. Update DB status → COMPLETED with result_json
"""

import io
import json
import os
import time
import uuid
from datetime import datetime, timezone

from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlmodel import SQLModel

from worker.celery_app import celery
from worker.scene_templates import pick_template

DATABASE_URL_SYNC = os.getenv(
    "DATABASE_URL_SYNC",
    "postgresql://aether:aether_secret@localhost:5432/aether",
)
MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "localhost:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "aether_minio")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "aether_minio_secret")
MINIO_BUCKET = os.getenv("MINIO_BUCKET", "aether-assets")
MINIO_PUBLIC_URL = os.getenv("MINIO_PUBLIC_URL", "http://localhost:9000")

sync_engine = create_engine(DATABASE_URL_SYNC, echo=False)


def _get_minio():
    from minio import Minio

    client = Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False,
    )
    if not client.bucket_exists(MINIO_BUCKET):
        client.make_bucket(MINIO_BUCKET)
    return client


@celery.task(name="worker.tasks.generate_scene", bind=True, max_retries=2)
def generate_scene(
    self,
    generation_id: str,
    prompt: str,
    style: str = "realistic",
    modifications: dict | None = None,
):
    """
    Mock AI scene generation task.

    Simulates a 3-second inference delay, then returns a structured
    scene JSON following the WorldLabs protocol.
    """
    from sqlalchemy import text

    gen_id = generation_id

    # ── 1. Mark PROCESSING ────────────────────────
    with Session(sync_engine) as session:
        session.execute(
            text(
                "UPDATE generations SET status = 'PROCESSING' WHERE id = :gid"
            ),
            {"gid": gen_id},
        )
        session.commit()

    try:
        # ── 2. Simulate AI generation delay ───────
        time.sleep(3)

        # ── 3. Build scene JSON ───────────────────
        scene_data = pick_template(prompt)

        # Inject metadata
        scene_data["metadata"] = {
            "generation_id": gen_id,
            "prompt": prompt,
            "style": style,
            "generated_at": datetime.now(timezone.utc).isoformat(),
        }

        # ── 4. Upload to MinIO ────────────────────
        try:
            minio_client = _get_minio()
            key = f"generations/{gen_id}/scene.json"
            payload = json.dumps(scene_data).encode("utf-8")
            minio_client.put_object(
                MINIO_BUCKET,
                key,
                io.BytesIO(payload),
                length=len(payload),
                content_type="application/json",
            )
            asset_url = f"{MINIO_PUBLIC_URL}/{MINIO_BUCKET}/{key}"
        except Exception as e:
            print(f"⚠️  MinIO upload skipped: {e}")
            asset_url = None

        # ── 5. Mark COMPLETED ─────────────────────
        now = datetime.now(timezone.utc).isoformat()
        with Session(sync_engine) as session:
            session.execute(
                text(
                    """
                    UPDATE generations
                    SET status = 'COMPLETED',
                        result_json = :rjson,
                        finished_at = :now
                    WHERE id = :gid
                    """
                ),
                {
                    "gid": gen_id,
                    "rjson": json.dumps(scene_data),
                    "now": now,
                },
            )

            # Also update the world's current asset URL
            session.execute(
                text(
                    """
                    UPDATE worlds
                    SET current_asset_url = :url
                    WHERE id = (
                        SELECT world_id FROM generations WHERE id = :gid
                    )
                    """
                ),
                {"url": asset_url, "gid": gen_id},
            )
            session.commit()

        return {"status": "COMPLETED", "generation_id": gen_id}

    except Exception as exc:
        # ── Mark FAILED ───────────────────────────
        with Session(sync_engine) as session:
            session.execute(
                text(
                    """
                    UPDATE generations
                    SET status = 'FAILED',
                        error_message = :err,
                        finished_at = :now
                    WHERE id = :gid
                    """
                ),
                {
                    "gid": gen_id,
                    "err": str(exc)[:1024],
                    "now": datetime.now(timezone.utc).isoformat(),
                },
            )
            session.commit()
        raise self.retry(exc=exc, countdown=5)
