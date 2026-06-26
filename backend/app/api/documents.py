"""
Endpoints API pour la gestion des documents.
"""
from fastapi import APIRouter, UploadFile, File, HTTPException, Depends

from app.schemas.document import (
    DocumentResponse,
    DocumentListResponse,
    UploadResponse,
    DeleteResponse,
)
from app.services.document_service import DocumentService
from app.utils.file_validator import FileValidator
from app.core.logging_config import app_logger

router = APIRouter(prefix="/api/v1", tags=["Documents"])


def get_document_service() -> DocumentService:
    from app.main import document_service
    return document_service


@router.post("/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    document_service: DocumentService = Depends(get_document_service),
):
    """Upload et indexation d'un document (PDF, DOCX, TXT)."""
    content = await file.read()
    is_valid, error_message = FileValidator.validate(file.filename or "", content)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_message)

    try:
        document = await document_service.process_upload(file.filename, content)
        return UploadResponse(
            message="Document uploadé et indexé avec succès",
            document_id=document.id,
            filename=document.filename,
        )
    except Exception as e:
        app_logger.error(f"Erreur upload : {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/documents", response_model=DocumentListResponse)
async def list_documents(
    document_service: DocumentService = Depends(get_document_service),
):
    """Liste tous les documents indexés."""
    documents = document_service.get_all_documents()
    return DocumentListResponse(
        documents=[
            DocumentResponse(
                id=d.id,
                filename=d.filename,
                original_filename=d.original_filename,
                file_type=d.file_type.value,
                file_size=d.file_size,
                chunks_count=d.chunks_count,
                status=d.status.value,
                created_at=d.created_at,
                updated_at=d.updated_at,
                error_message=d.error_message,
            )
            for d in documents
        ],
        total=len(documents),
    )


@router.delete("/documents/{document_id}", response_model=DeleteResponse)
async def delete_document(
    document_id: str,
    document_service: DocumentService = Depends(get_document_service),
):
    """Supprime un document et ses vecteurs associés."""
    if not document_service.delete_document(document_id):
        raise HTTPException(status_code=404, detail="Document non trouvé")
    return DeleteResponse(
        message="Document supprimé avec succès",
        document_id=document_id,
    )
