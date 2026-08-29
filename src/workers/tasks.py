from src.workers.celery_app import celery_app
from src.storage.s3_client import minio_client
from src.engine.pipeline import DocumentPipeline
import tempfile
import os
import structlog
import traceback

logger = structlog.get_logger(__name__)

# Initialize pipeline once per worker process to keep the model in VRAM
pipeline = DocumentPipeline()

@celery_app.task(bind=True, name="process_document_task")
def process_document_task(self, task_id: str, object_name: str, language: str = "Japanese"):
    logger.info("processing_started", task_id=task_id, object_name=object_name, language=language)
    
    with tempfile.TemporaryDirectory() as temp_dir:
        file_extension = object_name.split('.')[-1]
        local_file_path = os.path.join(temp_dir, f"input.{file_extension}")
        
        with open(local_file_path, "wb") as f:
            success = minio_client.download_fileobj(object_name, f)
            if not success:
                logger.error("processing_failed", error="Download failed", task_id=task_id)
                self.update_state(state='FAILURE', meta={'exc_type': 'DownloadError', 'exc_message': 'Failed to download file from MinIO'})
                raise Exception("Failed to download file from MinIO")

        try:
            # Run the extraction pipeline
            result = pipeline.process(local_file_path, target_language=language)
            
            logger.info("processing_completed", task_id=task_id)
            return result
            
        except Exception as e:
            error_trace = traceback.format_exc()
            logger.error("processing_failed", error=str(e), trace=error_trace, task_id=task_id)
            self.update_state(state='FAILURE', meta={'exc_type': type(e).__name__, 'exc_message': str(e)})
            raise e
