"""
Utils Module - Utilitaires et fonctions auxiliaires

Ce module regroupe les fonctions utilitaires utilisées par différents
composants de l'application.

Utilitaires disponibles :
    - FileValidator : Validation des fichiers uploadés
        - Vérification des extensions autorisées
        - Détection des types MIME
        - Limitation de la taille des fichiers
        - Nettoyage des noms de fichiers
    
    - TextProcessor : Extraction et nettoyage de texte
        - Extraction depuis PDF (PyPDF2)
        - Extraction depuis DOCX (python-docx)
        - Extraction depuis TXT (multi-encodage)
        - Normalisation et nettoyage du texte

Ces utilitaires sont conçus pour être réutilisables et extensibles,
notamment pour l'ajout futur de nouveaux formats de documents.
"""

from app.utils.file_validator import FileValidator
from app.utils.text_processor import TextProcessor

__all__ = [
    "FileValidator",
    "TextProcessor",
]
