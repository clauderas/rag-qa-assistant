"""
Modèles de données pour les documents.
Utilise Pydantic pour la validation des données.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from enum import Enum
import uuid


class DocumentType(str, Enum):
    """Types de documents supportés"""
    PDF = "pdf"
    DOCX = "docx"
    TXT = "txt"


class DocumentStatus(str, Enum):
    """Statuts possibles pour un document"""
    UPLOADING = "uploading"
    PROCESSING = "processing"
    READY = "ready"
    ERROR = "error"
    DELETED = "deleted"


class Document(BaseModel):
    """Modèle de document principal"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    filename: str
    original_filename: str
    file_type: DocumentType
    file_size: int
    chunks_count: int = 0
    status: DocumentStatus = DocumentStatus.UPLOADING
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)
    error_message: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "123e4567-e89b-12d3-a456-426614174000",
                "filename": "doc_123e4567.pdf",
                "original_filename": "rapport.pdf",
                "file_type": "pdf",
                "file_size": 1024000,
                "chunks_count": 15,
                "status": "ready",
                "created_at": "2024-01-01T00:00:00",
                "updated_at": "2024-01-01T00:00:00"
            }
        }


class DocumentChunk(BaseModel):
    """Modèle pour un chunk de document"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    document_id: str
    content: str
    chunk_index: int
    metadata: dict = Field(default_factory=dict)
