"""
Module de récupération de contexte pour le RAG.
Recherche sémantique et récupération des chunks pertinents.
"""
from asyncio.log import logger
from typing import List, Dict
from app.services.vector_store_service import VectorStoreService
from app.core.config import settings
from app.core.logging_config import app_logger


class ContextRetriever:
    """Récupérateur de contexte pour le système RAG"""
    
    def __init__(self, vector_store_service: VectorStoreService):
        """
        Initialise le retriever.
        
        Args:
            vector_store_service: Service de vector store pour la recherche
        """
        self.vector_store = vector_store_service
    
    def retrieve(self, question: str, top_k: int = None) -> List[Dict]:
        """
        Récupère les chunks les plus pertinents pour une question.
        
        Args:
            question: Question de l'utilisateur
            top_k: Nombre de chunks à récupérer
            
        Returns:
            Liste des chunks pertinents avec scores
        """
        top_k = top_k or settings.TOP_K
        
        app_logger.info(f"Recherche de contexte pour la question : {question[:100]}...")
        logger.info("Étape 1 : génération embedding question")

        question_embedding = self.embedding_service.embed_query(question)

        logger.info("Étape 2 : embedding terminé")

        results = self.vector_store.search(question_embedding, k=5)

        logger.info(f"Étape 3 : FAISS terminé ({len(results)} résultats)")  
        
        # Recherche sémantique
        results = self.vector_store.search(question, k=top_k)
        
        if not results:
            app_logger.warning("Aucun résultat trouvé pour la question")
            return []
        
        # Tri par score de pertinence
        results.sort(key=lambda x: x['score'], reverse=True)
        
        app_logger.info(
            f"{len(results)} chunks récupérés (meilleur score: {results[0]['score']:.3f})"
        )
        
        return results
    
    def format_context(self, results: List[Dict]) -> str:
        """
        Formate les résultats de recherche en contexte pour le LLM.
        
        Args:
            results: Résultats de la recherche
            
        Returns:
            Contexte formaté
        """
        if not results:
            return "Aucun contexte disponible."
        
        context_parts = []
        
        for i, result in enumerate(results, 1):
            context_parts.append(
                f"[Document {i} - {result.get('document_name', 'Inconnu')}]\n"
                f"{result['content']}\n"
            )
        
        context = "\n".join(context_parts)
        return context
