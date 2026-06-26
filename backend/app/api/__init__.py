"""
API Module - Endpoints REST de l'application

Ce module contient les routeurs FastAPI pour exposer les fonctionnalités
du système RAG QA Assistant via une API REST.

Endpoints disponibles :
    POST /api/v1/upload          : Upload de documents
    GET  /api/v1/documents       : Liste des documents
    DELETE /api/v1/documents/{id} : Suppression d'un document
    POST /api/v1/ask             : Question-réponse RAG
    GET  /health                 : État de santé du système

Chaque sous-module définit un routeur FastAPI indépendant qui est ensuite
inclus dans l'application principale (main.py).
"""

from app.api.documents import router as documents_router
from app.api.qa import router as qa_router
from app.api.health import router as health_router

__all__ = [
    "documents_router",
    "qa_router", 
    "health_router",
]
