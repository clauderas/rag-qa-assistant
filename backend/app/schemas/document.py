"""
Schémas Pydantic pour l'API Document.
Validation des requêtes et réponses API.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, List


class DocumentResponse(BaseModel):
    """Réponse API pour un document"""
    id: str
    filename: str
    original_filename: str
    file_type: str
    file_size: int
    chunks_count: int
    status: str
    created_at: datetime
    updated_at: datetime
    error_message: Optional[str] = None
    
    class Config:
        from_attributes = True


class DocumentListResponse(BaseModel):
    """Réponse API pour la liste des documents"""
    documents: List[DocumentResponse]
    total: int
    page: int = 1
    page_size: int = 10


class UploadResponse(BaseModel):
    """Réponse API pour l'upload de document"""
    message: str
    document_id: str
    filename: str


class DeleteResponse(BaseModel):
    """Réponse API pour la suppression de document"""
    message: str
    document_id: str
