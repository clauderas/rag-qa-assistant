"""
Module de génération de réponses RAG.
Combine le contexte récupéré avec le LLM pour générer des réponses.
"""
from asyncio.log import logger
import time
from typing import List, Dict, Tuple
from app.services.groq_service import GroqService
from app.rag.retriever import ContextRetriever
from app.services.evaluation_service import EvaluationService
from app.core.config import settings
from app.core.logging_config import app_logger


class RAGGenerator:
    """Générateur de réponses pour le système RAG"""
    
    SYSTEM_PROMPT = """Vous êtes un assistant IA spécialisé dans la réponse aux questions basées UNIQUEMENT sur le contexte fourni.

Règles strictes :
1. Répondez UNIQUEMENT à partir des informations présentes dans le contexte fourni.
2. Si l'information n'est pas dans le contexte, répondez EXACTEMENT : "Je ne trouve pas cette information dans les documents disponibles."
3. N'inventez JAMAIS d'informations.
4. Si le contexte contient des informations partielles, indiquez clairement les limites de votre réponse.
5. Citez les documents sources dans votre réponse quand c'est pertinent.
6. Soyez précis et concis.
7. Utilisez un langage professionnel en français."""

    def __init__(
        self,
        groq_service: GroqService,
        context_retriever: ContextRetriever,
        evaluation_service: EvaluationService
    ):
        """
        Initialise le générateur RAG.
        
        Args:
            groq_service: Service de génération Groq
            context_retriever: Récupérateur de contexte
            evaluation_service: Service d'évaluation
        """
        self.groq_service = groq_service
        self.context_retriever = context_retriever
        self.evaluation_service = evaluation_service
    
    def generate(self, question: str) -> Tuple[str, List[Dict], float, float]:
        """
        Génère une réponse à une question en utilisant le RAG.
        
        Args:
            question: Question de l'utilisateur
            
        Returns:
            Tuple (réponse, sources, score_confiance, temps_traitement)
        """
        start_time = time.time()
        
        app_logger.info(f"Génération de réponse pour : {question[:100]}...")
        
        # Récupération du contexte
        results = self.context_retriever.retrieve(question)
        
        if not results:
            app_logger.warning("Aucun contexte trouvé")
            answer = "Je ne trouve pas cette information dans les documents disponibles."
            processing_time = time.time() - start_time
            return answer, [], 0.0, processing_time
        
        # Formatage du contexte
        context = self.context_retriever.format_context(results)
        
        # Construction du prompt
        user_prompt = f"""Contexte :
{context}

Question : {question}

Réponse (basée uniquement sur le contexte ci-dessus) :"""
        
        # Génération de la réponse
        answer = self.groq_service.generate(
            system_prompt=self.SYSTEM_PROMPT,
            user_prompt=user_prompt,
            temperature=settings.GROQ_TEMPERATURE,
            max_tokens=settings.GROQ_MAX_TOKENS
        )
        
        # Évaluation de la réponse
        confidence_score = self.evaluation_service.evaluate_answer(
            question=question,
            answer=answer,
            sources=results
        )
        
        processing_time = time.time() - start_time
        
        app_logger.info(
            f"Réponse générée en {processing_time:.2f}s "
            f"(confiance: {confidence_score:.2f})"
        )
        logger.info("Étape 4 : contexte récupéré")

        response = self.groq_service.generate(...)

        logger.info("Étape 5 : réponse Groq reçue")

        # Formatage des sources
        sources = [
            {
                'content': result['content'][:200] + "...",  # Troncature pour l'affichage
                'document_name': result.get('document_name', 'Inconnu'),
                'chunk_index': result.get('chunk_index', 0),
                'relevance_score': result['score']
            }
            for result in results
        ]
        
        return answer, sources, confidence_score, processing_time
