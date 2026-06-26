"""
Point d'entrée principal de l'application FastAPI.
Initialise tous les services et configure l'API.
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import settings
from app.core.logging_config import app_logger
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService
from app.services.groq_service import GroqService
from app.services.document_service import DocumentService
from app.services.evaluation_service import EvaluationService
from app.rag.retriever import ContextRetriever
from app.rag.generator import RAGGenerator
from app.api import documents, qa, health

# Services globaux
embedding_service = None
vector_store_service = None
groq_service = None
document_service = None
evaluation_service = None
context_retriever = None
rag_generator = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Gestion du cycle de vie de l'application.
    Initialise les services au démarrage et nettoie à l'arrêt.
    """
    global embedding_service, vector_store_service, groq_service
    global document_service, evaluation_service, context_retriever, rag_generator
    
    app_logger.info(f"Démarrage de {settings.APP_NAME} v{settings.APP_VERSION}")
    
    # Initialisation des services
    app_logger.info("Initialisation des services...")
    
    embedding_service = EmbeddingService()
    vector_store_service = VectorStoreService(embedding_service)
    groq_service = GroqService()
    evaluation_service = EvaluationService(embedding_service)
    document_service = DocumentService(embedding_service, vector_store_service)
    context_retriever = ContextRetriever(vector_store_service)
    rag_generator = RAGGenerator(groq_service, context_retriever, evaluation_service)
    
    app_logger.info("Tous les services sont initialisés")
    
    yield
    
    app_logger.info(f"Arrêt de {settings.APP_NAME}")


# Création de l'application FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Système RAG de Question-Réponse basé sur des documents",
    lifespan=lifespan
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en production
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routers
app.include_router(documents.router)
app.include_router(qa.router)
app.include_router(health.router)


@app.get("/")
async def root():
    """Endpoint racine"""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG
    )
