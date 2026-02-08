"""MinIO object storage helpers."""

import io
import json
from minio import Minio

from app.config import settings


def get_minio_client() -> Minio:
    """Create a MinIO client."""
    return Minio(
        settings.MINIO_ENDPOINT,
        access_key=settings.MINIO_ACCESS_KEY,
        secret_key=settings.MINIO_SECRET_KEY,
        secure=settings.MINIO_SECURE,
    )


def ensure_bucket(client: Minio, bucket: str) -> None:
    """Create the bucket if it doesn't already exist."""
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)


def upload_json(client: Minio, bucket: str, key: str, data: dict) -> str:
    """Upload a JSON object and return the public URL."""
    payload = json.dumps(data).encode("utf-8")
    client.put_object(
        bucket,
        key,
        io.BytesIO(payload),
        length=len(payload),
        content_type="application/json",
    )
    return f"{settings.MINIO_PUBLIC_URL}/{bucket}/{key}"
