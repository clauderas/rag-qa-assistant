"""
Module de chunking intelligent pour la division des documents.
Utilise RecursiveCharacterTextSplitter de LangChain.
"""
from langchain.text_splitter import RecursiveCharacterTextSplitter
from typing import List
from app.core.config import settings
from app.core.logging_config import app_logger


class DocumentChunker:
    """Diviseur de documents en chunks optimisés pour le RAG"""
    
    def __init__(
        self,
        chunk_size: int = None,
        chunk_overlap: int = None
    ):
        """
        Initialise le chunker avec les paramètres de configuration.
        
        Args:
            chunk_size: Taille des chunks en caractères
            chunk_overlap: Chevauchement entre les chunks
        """
        self.chunk_size = chunk_size or settings.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or settings.CHUNK_OVERLAP
        
        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.chunk_size,
            chunk_overlap=self.chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", ". ", " ", ""],  # Priorité des séparateurs
            is_separator_regex=False
        )
        
        app_logger.info(
            f"Chunker initialisé : chunk_size={self.chunk_size}, "
            f"chunk_overlap={self.chunk_overlap}"
        )
    
    def split_text(self, text: str) -> List[str]:
        """
        Divise un texte en chunks optimisés.
        
        Args:
            text: Texte à diviser
            
        Returns:
            Liste des chunks de texte
        """
        if not text:
            app_logger.warning("Texte vide fourni au chunker")
            return []
        
        try:
            chunks = self.splitter.split_text(text)
            
            # Filtrage des chunks vides ou trop courts
            min_chunk_size = 50
            filtered_chunks = [
                chunk for chunk in chunks 
                if len(chunk.strip()) >= min_chunk_size
            ]
            
            app_logger.info(
                f"Texte divisé en {len(filtered_chunks)} chunks "
                f"(taille moyenne: {sum(len(c) for c in filtered_chunks) / max(len(filtered_chunks), 1):.0f} caractères)"
            )
            
            return filtered_chunks
            
        except Exception as e:
            app_logger.error(f"Erreur lors du chunking : {str(e)}")
            raise
    
    def split_documents(self, texts: List[str]) -> List[str]:
        """
        Divise plusieurs textes en chunks.
        
        Args:
            texts: Liste de textes à diviser
            
        Returns:
            Liste de tous les chunks
        """
        all_chunks = []
        for text in texts:
            chunks = self.split_text(text)
            all_chunks.extend(chunks)
        
        return all_chunks
