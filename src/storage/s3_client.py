import boto3
from botocore.client import Config
from botocore.exceptions import ClientError
import structlog
from src.core.config import settings

logger = structlog.get_logger(__name__)

class MinioClient:
    def __init__(self):
        protocol = "https" if settings.MINIO_SECURE else "http"
        endpoint_url = f"{protocol}://{settings.MINIO_ENDPOINT}"
        self.client = boto3.client(
            "s3",
            endpoint_url=endpoint_url,
            aws_access_key_id=settings.MINIO_ACCESS_KEY,
            aws_secret_access_key=settings.MINIO_SECRET_KEY,
            config=Config(signature_version="s3v4"),
            region_name="us-east-1"
        )
        self.bucket = settings.MINIO_BUCKET_NAME

    def upload_fileobj(self, file_obj, object_name: str, content_type: str) -> bool:
        try:
            self.client.upload_fileobj(
                file_obj,
                self.bucket,
                object_name,
                ExtraArgs={"ContentType": content_type}
            )
            logger.info("file_uploaded_to_minio", object_name=object_name)
            return True
        except ClientError as e:
            logger.error("minio_upload_error", error=str(e), object_name=object_name)
            return False

    def get_presigned_url(self, object_name: str, expiration: int = 3600) -> str:
        try:
            response = self.client.generate_presigned_url(
                "get_object",
                Params={"Bucket": self.bucket, "Key": object_name},
                ExpiresIn=expiration
            )
            return response
        except ClientError as e:
            logger.error("minio_presigned_url_error", error=str(e))
            return ""

    def download_fileobj(self, object_name: str, file_obj) -> bool:
        try:
            self.client.download_fileobj(self.bucket, object_name, file_obj)
            return True
        except ClientError as e:
            logger.error("minio_download_error", error=str(e), object_name=object_name)
            return False

minio_client = MinioClient()
