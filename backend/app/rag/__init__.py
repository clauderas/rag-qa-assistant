"""
RAG Module - Pipeline de génération augmentée par récupération

Ce module implémente le pipeline RAG complet en trois étapes :
    1. Chunking    : Division des documents en fragments optimisés
    2. Retrieval   : Recherche sémantique des fragments pertinents
    3. Generation  : Génération de réponses avec contexte enrichi

Composants du pipeline :
    - DocumentChunker  : Découpage intelligent avec RecursiveCharacterTextSplitter
    - ContextRetriever : Recherche FAISS et formatage du contexte
    - RAGGenerator     : Orchestration complète question → réponse

Flux de données :
    Document → Chunker → Chunks → EmbeddingService → FAISS
    Question → Retriever → Contexte → Generator (LLaMA 3) → Réponse

Configuration :
    Les paramètres de chunking (taille, chevauchement) et de recherche
    (top-k) sont configurables dans le fichier .env via le module core.config.
"""

from app.rag.chunker import DocumentChunker
from app.rag.retriever import ContextRetriever
from app.rag.generator import RAGGenerator

__all__ = [
    "DocumentChunker",
    "ContextRetriever",
    "RAGGenerator",
]
