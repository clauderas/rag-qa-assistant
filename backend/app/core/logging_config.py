"""
Configuration du logging pour l'application RAG QA Assistant.
Utilise Loguru pour une journalisation avancée et structurée.
"""
from loguru import logger
import sys
from app.core.config import settings


def setup_logging():
    """Configure le système de logging avec rotation et formatage"""
    
    # Suppression du handler par défaut
    logger.remove()
    
    # Configuration du format de log
    log_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    # Log console avec couleurs
    logger.add(
        sys.stdout,
        format=log_format,
        level="DEBUG" if settings.DEBUG else "INFO",
        colorize=True
    )
    
    # Log fichier avec rotation
    logger.add(
        settings.log_file,
        format=log_format,
        level="INFO",
        rotation="10 MB",  # Rotation quand le fichier atteint 10MB
        retention="7 days",  # Conservation des logs pendant 7 jours
        compression="zip",  # Compression des anciens logs
        serialize=False
    )
    
    return logger


# Logger global
app_logger = setup_logging()
