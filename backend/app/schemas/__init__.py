"""
Schémas Pydantic pour l'API REST.
"""
from app.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
    UploadResponse,
    DeleteResponse,
)
from app.schemas.qa import (
    QuestionRequest,
    AnswerResponse,
    Source,
    HealthResponse,
)

__all__ = [
    "DocumentResponse",
    "DocumentListResponse",
    "UploadResponse",
    "DeleteResponse",
    "QuestionRequest",
    "AnswerResponse",
    "Source",
    "HealthResponse",
]
