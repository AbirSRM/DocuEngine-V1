from fastapi import APIRouter
from src.core.config import settings
from src.storage.s3_client import minio_client
import redis

router = APIRouter()

@router.get("/health")
async def health_check():
    health_status = {
        "status": "ok",
        "redis": "down",
        "minio": "down"
    }

    # Check Redis
    try:
        r = redis.from_url(settings.REDIS_URL)
        if r.ping():
            health_status["redis"] = "up"
    except Exception:
        pass

    # Check MinIO
    try:
        # Just listing buckets to check connectivity
        minio_client.client.list_buckets()
        health_status["minio"] = "up"
    except Exception:
        pass

    if health_status["redis"] == "down" or health_status["minio"] == "down":
        health_status["status"] = "degraded"

    return health_status
