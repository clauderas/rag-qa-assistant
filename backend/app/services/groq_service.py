"""
Service d'intégration avec l'API Groq pour la génération de réponses.
Gère la communication avec le modèle LLaMA 3, les timeouts et les retries.
"""
from groq import Groq
from typing import Optional, List, Dict
import time
from app.core.config import settings
from app.core.logging_config import app_logger


class GroqService:
    """Service de génération de texte via l'API Groq"""
    
    def __init__(self):
        """Initialise le client Groq"""
        if not settings.GROQ_API_KEY:
            raise ValueError("GROQ_API_KEY n'est pas définie dans les variables d'environnement")
        
        self.client = Groq(api_key=settings.GROQ_API_KEY)
        self.model = settings.GROQ_MODEL
        app_logger.info(f"Service Groq initialisé avec le modèle {self.model}")
    
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        timeout: Optional[int] = None
    ) -> str:
        """
        Génère une réponse via l'API Groq.
        
        Args:
            system_prompt: Prompt système définissant le comportement
            user_prompt: Prompt utilisateur avec le contexte
            temperature: Température pour la génération
            max_tokens: Nombre maximum de tokens
            timeout: Timeout en secondes
            
        Returns:
            Réponse générée
            
        Raises:
            Exception: Si l'appel API échoue
        """
        temperature = temperature or settings.GROQ_TEMPERATURE
        max_tokens = max_tokens or settings.GROQ_MAX_TOKENS
        timeout = timeout or settings.GROQ_TIMEOUT
        
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ]
        
        retries = 0
        last_error = None
        
        while retries <= settings.GROQ_MAX_RETRIES:
            try:
                app_logger.debug(f"Appel Groq API (tentative {retries + 1})")
                start_time = time.time()
                
                # Appel à l'API Groq
                completion = self.client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=timeout
                )
                
                response_time = time.time() - start_time
                response = completion.choices[0].message.content
                
                app_logger.debug(
                    f"Réponse générée en {response_time:.2f}s "
                    f"({len(response)} caractères)"
                )
                
                return response
                
            except Exception as e:
                retries += 1
                last_error = e
                app_logger.warning(f"Erreur Groq API (tentative {retries}): {str(e)}")
                
                if retries <= settings.GROQ_MAX_RETRIES:
                    # Attente exponentielle
                    wait_time = 2 ** retries
                    app_logger.info(f"Nouvelle tentative dans {wait_time}s")
                    time.sleep(wait_time)
                else:
                    app_logger.error(
                        f"Échec après {settings.GROQ_MAX_RETRIES} tentatives : {str(last_error)}"
                    )
                    raise last_error
        
        raise last_error
    
    def check_health(self) -> bool:
        """
        Vérifie la disponibilité de l'API Groq.
        
        Returns:
            True si l'API est accessible
        """
        try:
            # Test simple
            test_response = self.generate(
                system_prompt="Vous êtes un assistant.",
                user_prompt="Répondez 'OK'.",
                max_tokens=5,
                timeout=10
            )
            return True
        except Exception as e:
            app_logger.error(f"Échec du health check Groq : {str(e)}")
            return False
