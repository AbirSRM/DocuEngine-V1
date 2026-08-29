from fastapi import APIRouter, UploadFile, File, Form, HTTPException, status
import uuid
import structlog
from src.schemas.document import DocumentProcessResponse, TaskStatusResponse
from src.storage.s3_client import minio_client
from src.workers.tasks import process_document_task
from celery.result import AsyncResult
from src.core.telemetry import REQUEST_COUNT, REQUEST_LATENCY
import time

router = APIRouter()
logger = structlog.get_logger(__name__)


@router.post("/process", response_model=DocumentProcessResponse, status_code=status.HTTP_202_ACCEPTED)
async def process_document(file: UploadFile = File(...), language: str = Form("Japanese")):
    start_time = time.time()
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    file_extension = file.filename.split('.')[-1].lower()
    if file_extension not in ["pdf", "png", "jpg", "jpeg"]:
        raise HTTPException(status_code=400, detail="Unsupported file format")

    task_id = str(uuid.uuid4())
    object_name = f"uploads/{task_id}.{file_extension}"

    # Ensure content_type is strictly a string (fallback to application/octet-stream if None)
    content_type = file.content_type or "application/octet-stream"

    # Upload to MinIO
    uploaded = minio_client.upload_fileobj(file.file, object_name, content_type)
    if not uploaded:
        raise HTTPException(status_code=500, detail="Failed to upload file to storage")

    # Enqueue Celery Task
    process_document_task.apply_async(args=[task_id, object_name, language], task_id=task_id)
    logger.info("document_process_enqueued", task_id=task_id, filename=file.filename)
    
    REQUEST_COUNT.labels(method="POST", endpoint="/process", http_status=202).inc()
    REQUEST_LATENCY.labels(method="POST", endpoint="/process").observe(time.time() - start_time)

    return DocumentProcessResponse(task_id=task_id)


@router.get("/{task_id}", response_model=TaskStatusResponse)
async def get_task_status(task_id: str):
    start_time = time.time()
    task_result = AsyncResult(task_id)
    
    response = TaskStatusResponse(
        task_id=task_id,
        status=task_result.status,
    )
    
    if task_result.ready():
        if task_result.successful():
            response.result = task_result.result
        else:
            response.error = str(task_result.result)

    REQUEST_COUNT.labels(method="GET", endpoint="/{task_id}", http_status=200).inc()
    REQUEST_LATENCY.labels(method="GET", endpoint="/{task_id}").observe(time.time() - start_time)

    return response