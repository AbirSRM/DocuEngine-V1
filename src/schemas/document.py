from pydantic import BaseModel, Field
from typing import Optional, Any

class DocumentProcessResponse(BaseModel):
    task_id: str
    status: str = "PENDING"
    message: str = "Document accepted for processing"

class TaskStatusResponse(BaseModel):
    task_id: str
    status: str
    result: Optional[Any] = None
    error: Optional[str] = None
