"""
Service de génération d'embeddings avec Sentence Transformers.
Gère le chargement du modèle, le batch processing et la journalisation.
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import List, Union
import time
from app.core.config import settings
from app.core.logging_config import app_logger


class EmbeddingService:
    """Service de génération d'embeddings vectoriels"""
    
    def __init__(self):
        """Initialise le modèle d'embedding"""
        self.model_name = "all-MiniLM-L6-v2"
        self.model = None
        self.dimension = 384  # Dimension des embeddings pour all-MiniLM-L6-v2
        self._load_model()
    
    def _load_model(self):
        """Charge le modèle Sentence Transformer"""
        try:
            app_logger.info(f"Chargement du modèle d'embedding : {self.model_name}")
            start_time = time.time()
            
            self.model = SentenceTransformer(self.model_name)
            
            load_time = time.time() - start_time
            app_logger.info(f"Modèle chargé en {load_time:.2f}s")
            
            # Vérification de la dimension
            test_embedding = self.model.encode(["test"])
            self.dimension = test_embedding.shape[1]
            app_logger.info(f"Dimension des embeddings : {self.dimension}")
            
        except Exception as e:
            app_logger.error(f"Erreur lors du chargement du modèle : {str(e)}")
            raise
    
    def encode(
        self, 
        texts: Union[str, List[str]], 
        batch_size: int = 32,
        show_progress: bool = False
    ) -> np.ndarray:
        """
        Encode un ou plusieurs textes en embeddings.
        
        Args:
            texts: Texte ou liste de textes à encoder
            batch_size: Taille des batchs pour l'encodage
            show_progress: Afficher la progression
            
        Returns:
            Array numpy des embeddings (normalisés)
        """
        if self.model is None:
            raise RuntimeError("Modèle d'embedding non chargé")
        
        if isinstance(texts, str):
            texts = [texts]
        
        if not texts:
            raise ValueError("Aucun texte à encoder")
        
        try:
            app_logger.debug(f"Encodage de {len(texts)} textes (batch size: {batch_size})")
            start_time = time.time()
            
            # Encodage avec le modèle
            embeddings = self.model.encode(
                texts,
                batch_size=batch_size,
                show_progress_bar=show_progress,
                normalize_embeddings=True  # Normalisation L2 pour cosine similarity
            )
            
            encode_time = time.time() - start_time
            app_logger.debug(f"Encodage terminé en {encode_time:.2f}s")
            
            return embeddings
            
        except Exception as e:
            app_logger.error(f"Erreur lors de l'encodage : {str(e)}")
            raise
    
    def encode_single(self, text: str) -> np.ndarray:
        """
        Encode un seul texte en embedding.
        
        Args:
            text: Texte à encoder
            
        Returns:
            Vecteur d'embedding (1D)
        """
        embeddings = self.encode([text])
        return embeddings[0]
    
    def get_similarity(self, embedding1: np.ndarray, embedding2: np.ndarray) -> float:
        """
        Calcule la similarité cosinus entre deux embeddings.
        
        Args:
            embedding1: Premier embedding
            embedding2: Deuxième embedding
            
        Returns:
            Score de similarité entre 0 et 1
        """
        # Les embeddings sont déjà normalisés, le produit scalaire donne directement la similarité cosinus
        similarity = np.dot(embedding1, embedding2)
        # Clamp entre 0 et 1
        return max(0.0, min(1.0, float(similarity)))
