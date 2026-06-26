"""
Schémas Pydantic pour l'API Question-Réponse.
Validation des requêtes et réponses pour le système RAG.
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class QuestionRequest(BaseModel):
    """Requête de question"""
    question: str = Field(
        min_length=3,
        max_length=500,
        description="Question à poser au système"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "Quel est le chiffre d'affaires de l'entreprise ?"
            }
        }


class Source(BaseModel):
    """Source d'information pour une réponse"""
    content: str = Field(description="Contenu du chunk source")
    document_name: str = Field(description="Nom du document source")
    chunk_index: int = Field(description="Index du chunk dans le document")
    relevance_score: float = Field(description="Score de pertinence")
    
    class Config:
        json_schema_extra = {
            "example": {
                "content": "Le chiffre d'affaires 2023 est de 5 millions d'euros...",
                "document_name": "rapport_annuel.pdf",
                "chunk_index": 3,
                "relevance_score": 0.95
            }
        }


class AnswerResponse(BaseModel):
    """Réponse complète du système QA"""
    answer: str = Field(description="Réponse générée par le modèle")
    sources: List[Source] = Field(description="Sources utilisées")
    confidence_score: float = Field(
        ge=0.0,
        le=1.0,
        description="Score de confiance de la réponse"
    )
    processing_time: float = Field(description="Temps de traitement en secondes")
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "answer": "Le chiffre d'affaires 2023 est de 5 millions d'euros.",
                "sources": [
                    {
                        "content": "Le chiffre d'affaires 2023 est de 5 millions d'euros...",
                        "document_name": "rapport_annuel.pdf",
                        "chunk_index": 3,
                        "relevance_score": 0.95
                    }
                ],
                "confidence_score": 0.92,
                "processing_time": 1.23,
                "timestamp": "2024-01-01T00:00:00"
            }
        }


class HealthResponse(BaseModel):
    """Réponse pour le check de santé"""
    status: str
    version: str
    vector_store_size: int
    documents_count: int
    groq_api_status: bool
