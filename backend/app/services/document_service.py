"""
Service de gestion des documents.
Gère l'upload, le traitement, l'indexation et la suppression des documents.
"""
import asyncio
import shutil
import uuid
from pathlib import Path
from typing import List, Optional, BinaryIO
from datetime import datetime
import json

from app.core.config import settings
from app.core.logging_config import app_logger
from app.models.document import Document, DocumentStatus, DocumentType
from app.utils.file_validator import FileValidator
from app.utils.text_processor import TextProcessor
from app.rag.chunker import DocumentChunker
from app.services.embedding_service import EmbeddingService
from app.services.vector_store_service import VectorStoreService


class DocumentService:
    """Service de gestion du cycle de vie des documents"""
    
    def __init__(
        self,
        embedding_service: EmbeddingService,
        vector_store_service: VectorStoreService
    ):
        """
        Initialise le service de documents.
        
        Args:
            embedding_service: Service d'embedding
            vector_store_service: Service de vector store
        """
        self.embedding_service = embedding_service
        self.vector_store_service = vector_store_service
        self.chunker = DocumentChunker()
        
        # Création des répertoires
        settings.documents_dir
        settings.metadata_dir
        
        app_logger.info("Service de documents initialisé")
    
    async def process_upload(
        self,
        filename: str,
        content: bytes
    ) -> Document:
        """
        Traite l'upload d'un document complet.
        
        Args:
            filename: Nom original du fichier
            content: Contenu binaire du fichier
            
        Returns:
            Document traité
        """
        # Création du document
        document = Document(
            original_filename=filename,
            filename=FileValidator.sanitize_filename(filename),
            file_type=DocumentType(Path(filename).suffix.lower().lstrip(".")),
            file_size=len(content),
            status=DocumentStatus.UPLOADING
        )
        
        try:
            # Sauvegarde du fichier (opération I/O bloquante)
            file_path = settings.documents_dir / document.filename
            file_path = self._get_unique_filepath(file_path)
            document.filename = file_path.name
            
            # Exécution dans un thread pool pour éviter de bloquer l'event loop
            await asyncio.get_event_loop().run_in_executor(
                None, self._save_file_sync, file_path, content
            )
            
            app_logger.info(f"Fichier sauvegardé : {file_path}")
            
            # Traitement du document
            document.status = DocumentStatus.PROCESSING
            document.updated_at = datetime.now()
            
            # Extraction du texte (opération I/O intensive)
            text = await asyncio.get_event_loop().run_in_executor(
                None, TextProcessor.extract_text, file_path, document.file_type.value
            )
            
            # Chunking (opération CPU intensive)
            chunks = await asyncio.get_event_loop().run_in_executor(
                None, self.chunker.split_text, text
            )
            app_logger.info(f"Document divisé en {len(chunks)} chunks")
            
            # Indexation (opération CPU + I/O intensive)
            metadatas = [
                {
                    'content': chunk,
                    'document_name': document.original_filename,
                    'chunk_index': i,
                    'document_type': document.file_type.value
                }
                for i, chunk in enumerate(chunks)
            ]
            
            await asyncio.get_event_loop().run_in_executor(
                None, 
                self.vector_store_service.add_documents,
                chunks,
                metadatas,
                document.id
            )
            
            # Mise à jour du document
            document.chunks_count = len(chunks)
            document.status = DocumentStatus.READY
            document.updated_at = datetime.now()
            
            # Sauvegarde des métadonnées
            await asyncio.get_event_loop().run_in_executor(
                None, self._save_metadata, document
            )
            
            app_logger.info(f"Document traité avec succès : {document.id}")
            return document
            
        except Exception as e:
            document.status = DocumentStatus.ERROR
            document.error_message = str(e)
            document.updated_at = datetime.now()
            
            app_logger.error(f"Erreur lors du traitement du document : {str(e)}")
            raise
    
    def _save_file_sync(self, file_path: Path, content: bytes):
        """Sauvegarde synchrone du fichier"""
        with open(file_path, 'wb') as f:
            f.write(content)
    
    def get_document(self, document_id: str) -> Optional[Document]:
        """
        Récupère les informations d'un document.
        
        Args:
            document_id: ID du document
            
        Returns:
            Document ou None si non trouvé
        """
        metadata_path = settings.metadata_dir / f"{document_id}.json"
        
        if not metadata_path.exists():
            return None
        
        with open(metadata_path, 'r') as f:
            data = json.load(f)
        
        return Document(**data)
    
    def get_all_documents(self) -> List[Document]:
        """
        Récupère la liste de tous les documents.
        
        Returns:
            Liste des documents
        """
        documents = []
        
        for metadata_file in settings.metadata_dir.glob("*.json"):
            try:
                with open(metadata_file, 'r') as f:
                    data = json.load(f)
                documents.append(Document(**data))
            except Exception as e:
                app_logger.error(f"Erreur lors de la lecture de {metadata_file}: {str(e)}")
        
        return sorted(documents, key=lambda d: d.created_at, reverse=True)
    
    def delete_document(self, document_id: str) -> bool:
        """
        Supprime un document et ses données associées.
        
        Args:
            document_id: ID du document à supprimer
            
        Returns:
            True si supprimé avec succès
        """
        document = self.get_document(document_id)
        if not document:
            return False
        
        # Suppression du fichier physique
        file_path = settings.documents_dir / document.filename
        if file_path.exists():
            file_path.unlink()
        
        # Suppression des vecteurs
        self.vector_store_service.remove_document(document_id)
        
        # Suppression des métadonnées
        metadata_path = settings.metadata_dir / f"{document_id}.json"
        if metadata_path.exists():
            metadata_path.unlink()
        
        app_logger.info(f"Document supprimé : {document_id}")
        return True
    
    def _save_metadata(self, document: Document):
        """Sauvegarde les métadonnées d'un document"""
        metadata_path = settings.metadata_dir / f"{document.id}.json"
        
        with open(metadata_path, 'w') as f:
            json.dump(document.model_dump(), f, default=str, indent=2)
    
    def _get_unique_filepath(self, file_path: Path) -> Path:
        """Génère un chemin de fichier unique"""
        if not file_path.exists():
            return file_path
        
        stem = file_path.stem
        suffix = file_path.suffix
        counter = 1
        
        while file_path.exists():
            file_path = file_path.parent / f"{stem}_{counter}{suffix}"
            counter += 1
        
        return file_path
    
    def get_all_documents_sync(self) -> List[Document]:
        """Version synchrone de get_all_documents pour run_in_executor"""
        documents = []
        
        for metadata_file in settings.metadata_dir.glob("*.json"):
            try:
                with open(metadata_file, 'r') as f:
                    data = json.load(f)
                documents.append(Document(**data))
            except Exception as e:
                app_logger.error(f"Erreur lors de la lecture de {metadata_file}: {str(e)}")
        
        return sorted(documents, key=lambda d: d.created_at, reverse=True)
