"""
RAG QA Assistant - Backend Application

Système de Question-Réponse basé sur la génération augmentée par récupération (RAG).
Ce package contient l'ensemble du backend FastAPI avec :
- API REST pour la gestion des documents et le question-réponse
- Pipeline RAG complet (extraction, chunking, embedding, recherche, génération)
- Intégration avec FAISS pour la recherche vectorielle
- Service Groq pour la génération avec LLaMA 3

Architecture :
    api/        : Endpoints FastAPI
    core/       : Configuration et logging
    models/     : Modèles de données
    schemas/    : Schémas Pydantic pour la validation API
    services/   : Services métier (embedding, vector store, Groq, évaluation)
    rag/        : Pipeline RAG (chunker, retriever, generator)
    utils/      : Utilitaires (validation, traitement texte)
"""

__version__ = "1.0.0"
__author__ = "RAG QA Assistant Team"
__description__ = "Retrieval-Augmented Generation Question Answering System"
