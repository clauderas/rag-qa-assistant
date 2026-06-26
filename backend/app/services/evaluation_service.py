"""
Service d'évaluation des réponses du système RAG.
Calcule des métriques de qualité et de pertinence.
"""
import numpy as np
from typing import List, Dict
from app.services.embedding_service import EmbeddingService
from app.core.logging_config import app_logger


class EvaluationService:
    """Service d'évaluation des réponses RAG"""
    
    def __init__(self, embedding_service: EmbeddingService):
        """
        Initialise le service d'évaluation.
        
        Args:
            embedding_service: Service d'embedding pour les calculs de similarité
        """
        self.embedding_service = embedding_service
    
    def evaluate_answer(
        self,
        question: str,
        answer: str,
        sources: List[Dict]
    ) -> float:
        """
        Évalue la qualité d'une réponse en calculant un score de confiance.
        
        Méthodologie :
        - Similarité entre la question et la réponse
        - Similarité entre la réponse et les sources
        - Score de pertinence moyen des sources
        
        Args:
            question: Question posée
            answer: Réponse générée
            sources: Sources utilisées
            
        Returns:
            Score de confiance entre 0 et 1
        """
        try:
            scores = []
            
            # 1. Similarité question-réponse (pertinence)
            question_embedding = self.embedding_service.encode_single(question)
            answer_embedding = self.embedding_service.encode_single(answer)
            
            qa_similarity = self.embedding_service.get_similarity(
                question_embedding, 
                answer_embedding
            )
            scores.append(qa_similarity * 0.3)  # Poids 30%
            
            # 2. Similarité réponse-sources (fidélité)
            source_similarities: list[float] = []
            if sources:
                for source in sources:
                    source_embedding = self.embedding_service.encode_single(
                        source['content']
                    )
                    similarity = self.embedding_service.get_similarity(
                        answer_embedding,
                        source_embedding
                    )
                    source_similarities.append(similarity)
                
                avg_source_similarity = np.mean(source_similarities)
                scores.append(avg_source_similarity * 0.4)  # Poids 40%
            
            # 3. Score de pertinence des sources
            if sources:
                avg_relevance = np.mean([s['score'] for s in sources])
                scores.append(avg_relevance * 0.3)  # Poids 30%
            
            # Score final
            confidence_score = sum(scores)
            
            # Ajustement pour les réponses "non trouvé"
            if "ne trouve pas" in answer.lower() or "pas disponible" in answer.lower():
                confidence_score *= 0.5
            
            # Normalisation
            confidence_score = max(0.0, min(1.0, confidence_score))
            
            source_score = float(np.mean(source_similarities)) if sources else 0.0
            app_logger.debug(
                f"Score de confiance : {confidence_score:.3f} "
                f"(QA: {qa_similarity:.3f}, Sources: {source_score:.3f})"
            )
            
            return confidence_score
            
        except Exception as e:
            app_logger.error(f"Erreur lors de l'évaluation : {str(e)}")
            return 0.5  # Score par défaut en cas d'erreur
    
    def evaluate_retrieval(
        self,
        question: str,
        retrieved_chunks: List[Dict]
    ) -> Dict:
        """
        Évalue la qualité de la récupération.
        
        Args:
            question: Question posée
            retrieved_chunks: Chunks récupérés
            
        Returns:
            Métriques d'évaluation
        """
        if not retrieved_chunks:
            return {
                'precision': 0.0,
                'avg_relevance': 0.0,
                'max_relevance': 0.0
            }
        
        scores = [chunk['score'] for chunk in retrieved_chunks]
        
        return {
            'precision': len([s for s in scores if s >= 0.5]) / len(scores),
            'avg_relevance': float(np.mean(scores)),
            'max_relevance': float(np.max(scores))
        }
