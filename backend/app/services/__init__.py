"""
Services Module - Services métier de l'application

Ce module contient les services responsables de la logique métier
du système RAG QA Assistant. Chaque service est autonome et suit
le principe de responsabilité unique.

Services disponibles :
    - EmbeddingService : Génération d'embeddings vectoriels via Sentence Transformers
    - VectorStoreService : Gestion de la base vectorielle FAISS
    - GroqService : Interface avec l'API Groq pour LLaMA 3
    - DocumentService : Gestion du cycle de vie des documents
    - EvaluationService : Évaluation de la qualité des réponses

Ces services sont instanciés une fois au démarrage (singletons)
et injectés dans les composants qui en dépendent.

Dépendances entre services :
    VectorStoreService → EmbeddingService
    DocumentService → EmbeddingService + VectorStoreService
    EvaluationService → EmbeddingService
"""

from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService
from app.services.groq_service import GroqService
from app.services.document_service import DocumentService
from app.services.evaluation_service import EvaluationService

__all__ = [
    "EmbeddingService",
    "VectorStoreService",
    "GroqService",
    "DocumentService",
    "EvaluationService",
]
