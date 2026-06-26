"""
Endpoint de santé pour le monitoring du système.
"""
from fastapi import APIRouter, Depends
from app.schemas.qa import HealthResponse
from app.core.config import settings
from app.services.vector_store_service import VectorStoreService
from app.services.document_service import DocumentService
from app.services.groq_service import GroqService

router = APIRouter(prefix="/api/v1", tags=["Health"])


def get_services():
    """Récupère les services pour le health check"""
    from app.main import vector_store_service, document_service, groq_service
    return vector_store_service, document_service, groq_service


@router.get("/health", response_model=HealthResponse)
async def health_check(
    services: tuple = Depends(get_services)
):
    """
    Vérifie l'état de santé du système.
    
    Vérifie :
    - La base vectorielle
    - Les documents
    - La connexion à l'API Groq
    """
    vector_store_service, document_service, groq_service = services
    
    # Statistiques
    stats = vector_store_service.get_stats()
    documents = document_service.get_all_documents()
    
    # Vérification Groq
    groq_status = groq_service.check_health()
    
    return HealthResponse(
        status="healthy" if groq_status else "degraded",
        version=settings.APP_VERSION,
        vector_store_size=stats['total_vectors'],
        documents_count=len(documents),
        groq_api_status=groq_status
    )
