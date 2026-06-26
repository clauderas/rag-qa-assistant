"""
Utilitaire de validation des fichiers uploadés.
Vérifie les types MIME, extensions et tailles de fichiers.
"""
import magic
from pathlib import Path
from typing import Tuple
from app.core.config import settings
from app.core.logging_config import app_logger


class FileValidator:
    """Validateur de fichiers pour l'upload"""
    
    # Mapping extensions -> types MIME autorisés
    ALLOWED_MIME_TYPES = {
        "pdf": ["application/pdf"],
        "docx": [
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/octet-stream"
        ],
        "txt": ["text/plain"]
    }
    
    @classmethod
    def validate(cls, filename: str, content: bytes) -> Tuple[bool, str]:
        """
        Valide un fichier selon son extension, type MIME et taille.
        
        Args:
            filename: Nom original du fichier
            content: Contenu binaire du fichier
            
        Returns:
            Tuple (valide, message_erreur)
        """
        # Vérification de l'extension
        extension = cls._get_extension(filename)
        if not extension:
            return False, f"Extension de fichier non supportée. Extensions autorisées : {', '.join(settings.allowed_extensions_list)}"
        
        # Vérification de la taille
        if len(content) > settings.MAX_UPLOAD_SIZE:
            max_size_mb = settings.MAX_UPLOAD_SIZE / (1024 * 1024)
            return False, f"Fichier trop volumineux. Taille maximum : {max_size_mb:.1f} MB"
        
        if len(content) == 0:
            return False, "Le fichier est vide"
        
        # Vérification du type MIME
        mime_type = cls._detect_mime_type(content)
        if mime_type not in cls.ALLOWED_MIME_TYPES.get(extension, []):
            app_logger.warning(f"Type MIME non autorisé détecté : {mime_type} pour le fichier {filename}")
            return False, f"Type de fichier non autorisé : {mime_type}"
        
        app_logger.info(f"Fichier validé avec succès : {filename} ({extension}, {mime_type})")
        return True, ""
    
    @staticmethod
    def _get_extension(filename: str) -> str:
        """Extrait l'extension du fichier en minuscules"""
        return Path(filename).suffix.lower().lstrip(".")
    
    @staticmethod
    def _detect_mime_type(content: bytes) -> str:
        """Détecte le type MIME du contenu"""
        try:
            return magic.from_buffer(content, mime=True)
        except Exception as e:
            app_logger.warning(f"Impossible de détecter le type MIME : {str(e)}")
            return "application/octet-stream"
    
    @staticmethod
    def sanitize_filename(filename: str) -> str:
        """
        Nettoie le nom de fichier pour éviter les problèmes de sécurité.
        
        Args:
            filename: Nom de fichier à nettoyer
            
        Returns:
            Nom de fichier sécurisé
        """
        # Suppression des caractères dangereux
        safe_name = "".join(c for c in filename if c.isalnum() or c in "._- ")
        safe_name = safe_name.strip().replace(" ", "_")
        
        # Limitation de la longueur
        if len(safe_name) > 100:
            name, ext = Path(safe_name).stem, Path(safe_name).suffix
            safe_name = name[:100] + ext
        
        return safe_name or "unnamed_file"
