"""
Core Module - Configuration et composants fondamentaux

Ce module contient les éléments centraux de l'application :
    - Configuration via variables d'environnement (Settings)
    - Système de logging structuré
    - Gestion du cycle de vie de l'application

Les composants de ce module sont utilisés par tous les autres modules
et fournissent les fondations de l'application.

Exports principaux :
    - settings : Instance de configuration globale
    - app_logger : Logger configuré pour toute l'application
    - setup_logging : Fonction de configuration du logging
"""

from app.core.config import settings
from app.core.logging_config import app_logger, setup_logging

__all__ = [
    "settings",
    "app_logger",
    "setup_logging",
]
