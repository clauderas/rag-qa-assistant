"""
Service de gestion de la base vectorielle FAISS.
Gère la création, sauvegarde, chargement et mise à jour de l'index.
"""
import faiss
import numpy as np
import pickle
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from datetime import datetime
from app.core.config import settings
from app.core.logging_config import app_logger
from app.services.embedding_service import EmbeddingService


class VectorStoreService:
    """Service de gestion de la base vectorielle FAISS"""
    
    def __init__(self, embedding_service: EmbeddingService):
        """
        Initialise le service de vector store.
        
        Args:
            embedding_service: Service d'embedding pour les conversions
        """
        self.embedding_service = embedding_service
        self.index: Optional[faiss.Index] = None
        self.metadata: Dict[int, Dict] = {}
        self.dimension = embedding_service.dimension
        
        # Chargement de l'index existant
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Charge l'index existant ou en crée un nouveau"""
        index_path = settings.vector_store_dir / "faiss.index"
        metadata_path = settings.vector_store_dir / "metadata.pkl"
        
        if index_path.exists() and metadata_path.exists():
            try:
                app_logger.info("Chargement de l'index FAISS existant")
                self.index = faiss.read_index(str(index_path))
                
                with open(metadata_path, 'rb') as f:
                    self.metadata = pickle.load(f)
                
                app_logger.info(f"Index chargé : {self.index.ntotal} vecteurs")
            except Exception as e:
                app_logger.error(f"Erreur lors du chargement de l'index : {e}")
                self._create_new_index()
        else:
            app_logger.info("Création d'un nouvel index FAISS")
            self._create_new_index()
    
    def _create_new_index(self):
        """Crée un nouvel index FAISS avec similarité cosinus"""
        # IndexFlatIP pour la similarité cosinus (les vecteurs sont normalisés)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.metadata = {}
        app_logger.info(f"Nouvel index créé (dimension: {self.dimension})")
    
    def add_documents(
        self, 
        texts: List[str], 
        metadatas: List[Dict],
        document_id: str
    ) -> int:
        """
        Ajoute des documents à l'index vectoriel.
        
        Args:
            texts: Liste des textes à indexer
            metadatas: Métadonnées associées à chaque texte
            document_id: ID du document parent
            
        Returns:
            Nombre de vecteurs ajoutés
        """
        if not texts:
            app_logger.warning("Aucun texte à ajouter à l'index")
            return 0
        
        try:
            # Génération des embeddings
            app_logger.info(f"Génération des embeddings pour {len(texts)} chunks")
            embeddings = self.embedding_service.encode(texts)
            
            # Ajout à l'index
            start_idx = self.index.ntotal
            self.index.add(embeddings)
            
            # Mise à jour des métadonnées
            for i, metadata in enumerate(metadatas):
                idx = start_idx + i
                metadata.update({
                    'document_id': document_id,
                    'vector_id': idx,
                    'indexed_at': datetime.now().isoformat()
                })
                self.metadata[idx] = metadata
            
            # Sauvegarde
            self._save()
            
            app_logger.info(f"{len(texts)} vecteurs ajoutés à l'index (total: {self.index.ntotal})")
            return len(texts)
            
        except Exception as e:
            app_logger.error(f"Erreur lors de l'ajout à l'index : {str(e)}")
            raise
    
    def search(
        self, 
        query: str, 
        k: int = None
    ) -> List[Dict]:
        """
        Recherche sémantique dans l'index.
        
        Args:
            query: Texte de la requête
            k: Nombre de résultats (défaut: settings.TOP_K)
            
        Returns:
            Liste des résultats avec scores et métadonnées
        """
        if self.index is None or self.index.ntotal == 0:
            app_logger.warning("Index vide, aucune recherche possible")
            return []
        
        k = k or settings.TOP_K
        k = min(k, self.index.ntotal)  # Ne pas demander plus que ce qui existe
        
        try:
            # Encodage de la requête
            query_embedding = self.embedding_service.encode_single(query)
            query_embedding = query_embedding.reshape(1, -1)
            
            # Recherche
            scores, indices = self.index.search(query_embedding, k)
            
            # Construction des résultats
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx != -1:  # -1 signifie pas de résultat
                    metadata = self.metadata.get(int(idx), {})
                    results.append({
                        'content': metadata.get('content', ''),
                        'document_id': metadata.get('document_id', ''),
                        'document_name': metadata.get('document_name', ''),
                        'chunk_index': metadata.get('chunk_index', 0),
                        'score': float(score),
                        'metadata': metadata
                    })
            
            # Filtrage par seuil de similarité
            filtered_results = [
                r for r in results 
                if r['score'] >= settings.SIMILARITY_THRESHOLD
            ]
            
            app_logger.info(
                f"Recherche : {len(filtered_results)}/{len(results)} résultats "
                f"au-dessus du seuil ({settings.SIMILARITY_THRESHOLD})"
            )
            
            return filtered_results
            
        except Exception as e:
            app_logger.error(f"Erreur lors de la recherche : {str(e)}")
            raise
    
    def remove_document(self, document_id: str):
        """
        Supprime tous les vecteurs associés à un document.
        Note: FAISS ne supporte pas la suppression directe, on reconstruit l'index.
        
        Args:
            document_id: ID du document à supprimer
        """
        if not self.metadata:
            return
        
        # Filtrage des métadonnées
        remaining_metadata = {
            idx: meta for idx, meta in self.metadata.items()
            if meta.get('document_id') != document_id
        }
        
        removed_count = len(self.metadata) - len(remaining_metadata)
        
        if removed_count == 0:
            app_logger.info(f"Aucun vecteur trouvé pour le document {document_id}")
            return
        
        # Reconstruction de l'index
        app_logger.info(f"Reconstruction de l'index sans les {removed_count} vecteurs supprimés")
        
        new_index = faiss.IndexFlatIP(self.dimension)
        
        if remaining_metadata:
            # Récupération des vecteurs restants
            old_vectors = np.zeros((self.index.ntotal, self.dimension))
            self.index.reconstruct_n(0, self.index.ntotal, old_vectors)
            
            # Ajout des vecteurs conservés
            remaining_indices = list(remaining_metadata.keys())
            new_vectors = old_vectors[remaining_indices]
            new_index.add(new_vectors)
            
            # Réindexation des métadonnées
            new_metadata = {}
            for new_idx, old_idx in enumerate(remaining_indices):
                new_metadata[new_idx] = remaining_metadata[old_idx]
            self.metadata = new_metadata
        
        self.index = new_index
        
        # Sauvegarde
        self._save()
        
        app_logger.info(f"Index reconstruit : {self.index.ntotal} vecteurs restants")
    
    def _save(self):
        """Sauvegarde l'index et les métadonnées sur le disque"""
        try:
            index_path = settings.vector_store_dir / "faiss.index"
            metadata_path = settings.vector_store_dir / "metadata.pkl"
            
            # Sauvegarde de l'index
            faiss.write_index(self.index, str(index_path))
            
            # Sauvegarde des métadonnées
            with open(metadata_path, 'wb') as f:
                pickle.dump(self.metadata, f)
            
            app_logger.debug(f"Index sauvegardé : {self.index.ntotal} vecteurs")
            
        except Exception as e:
            app_logger.error(f"Erreur lors de la sauvegarde de l'index : {str(e)}")
            raise
    
    def get_stats(self) -> Dict:
        """
        Retourne les statistiques de l'index.
        
        Returns:
            Dictionnaire des statistiques
        """
        unique_documents = len(set(
            meta.get('document_id', '') 
            for meta in self.metadata.values()
        ))
        
        return {
            'total_vectors': self.index.ntotal if self.index else 0,
            'total_documents': unique_documents,
            'dimension': self.dimension,
            'index_size_mb': self._get_index_size()
        }
    
    def _get_index_size(self) -> float:
        """Calcule la taille de l'index en MB"""
        if not self.index:
            return 0.0
        
        index_path = settings.vector_store_dir / "faiss.index"
        if index_path.exists():
            return index_path.stat().st_size / (1024 * 1024)
        return 0.0
