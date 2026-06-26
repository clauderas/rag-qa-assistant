"""
Configuration centrale de l'application RAG QA Assistant.
Gère tous les paramètres de l'application via variables d'environnement.
"""
from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List
import os


class Settings(BaseSettings):
    """Configuration de l'application avec validation Pydantic"""
    
    # Application
    APP_NAME: str = "RAG QA Assistant"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # Groq Configuration
    GROQ_API_KEY: str
    GROQ_MODEL: str = "llama-3.3-70b-versatile"
    GROQ_TEMPERATURE: float = 0.1
    GROQ_MAX_TOKENS: int = 1000
    GROQ_TIMEOUT: int = 30
    GROQ_MAX_RETRIES: int = 3
    
    # Document Processing
    MAX_UPLOAD_SIZE: int = 10 * 1024 * 1024  # 10MB
    ALLOWED_EXTENSIONS: str = "pdf,docx,txt"
    
    @property
    def allowed_extensions_list(self) -> List[str]:
        """Convertit la chaîne d'extensions en liste"""
        return [ext.strip() for ext in self.ALLOWED_EXTENSIONS.split(",")]
    
    # Chunking Configuration
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    
    # Search Configuration
    TOP_K: int = 5
    SIMILARITY_THRESHOLD: float = 0.5
    
    # Paths Configuration
    DATA_DIR: str = "./data"
    LOG_DIR: str = "./logs"
    
    @property
    def documents_dir(self) -> Path:
        """Chemin du répertoire de documents"""
        path = Path(self.DATA_DIR) / "documents"
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @property
    def vector_store_dir(self) -> Path:
        """Chemin du répertoire de la base vectorielle"""
        path = Path(self.DATA_DIR) / "vectorstore"
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @property
    def metadata_dir(self) -> Path:
        """Chemin du répertoire de métadonnées"""
        path = Path(self.DATA_DIR) / "metadata"
        path.mkdir(parents=True, exist_ok=True)
        return path
    
    @property
    def log_file(self) -> Path:
        """Chemin du fichier de log"""
        path = Path(self.LOG_DIR)
        path.mkdir(parents=True, exist_ok=True)
        return path / "app.log"
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Instance globale de configuration
settings = Settings()
