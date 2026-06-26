"""
Endpoints API pour le système de Question-Réponse RAG.
"""
from fastapi import APIRouter, HTTPException, Depends

from app.schemas.qa import QuestionRequest, AnswerResponse, Source
from app.rag.generator import RAGGenerator
from app.core.logging_config import app_logger

router = APIRouter(prefix="/api/v1", tags=["QA"])


def get_rag_generator() -> RAGGenerator:
    """Dependency injection pour le générateur RAG"""
    from app.main import rag_generator
    return rag_generator


@router.post("/ask", response_model=AnswerResponse)
async def ask_question(
    request: QuestionRequest,
    rag_generator: RAGGenerator = Depends(get_rag_generator)
):
    """
    Pose une question au système RAG.
    
    Le système :
    1. Recherche les documents pertinents
    2. Récupère le contexte
    3. Génère une réponse avec LLaMA 3
    4. Évalue la confiance de la réponse
    """
    try:
        app_logger.info(f"Question reçue : {request.question[:100]}...")
        
        # Génération de la réponse
        answer, sources, confidence_score, processing_time = rag_generator.generate(
            request.question
        )
        
        # Formatage des sources
        formatted_sources = [
            Source(
                content=source['content'],
                document_name=source['document_name'],
                chunk_index=source['chunk_index'],
                relevance_score=source['relevance_score']
            )
            for source in sources
        ]
        
        return AnswerResponse(
            answer=answer,
            sources=formatted_sources,
            confidence_score=confidence_score,
            processing_time=round(processing_time, 2)
        )
        
    except Exception as e:
        app_logger.error(f"Erreur lors du traitement de la question : {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
