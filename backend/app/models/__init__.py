"""
Models Module - Modèles de données métier

Ce module définit les modèles de données représentant les entités
métier du système RAG QA Assistant.

Modèles disponibles :
    - Document : Représente un document uploadé avec son état
    - DocumentChunk : Représente un fragment de document indexé
    - DocumentType : Énumération des types de documents supportés
    - DocumentStatus : Énumération des états possibles d'un document

Ces modèles sont utilisés pour :
    - La persistance des métadonnées (JSON)
    - Le suivi du cycle de vie des documents
    - La validation des données internes
"""

from app.models.document import (
    Document,
    DocumentChunk,
    DocumentType,
    DocumentStatus,
)

__all__ = [
    "Document",
    "DocumentChunk", 
    "DocumentType",
    "DocumentStatus",
]
