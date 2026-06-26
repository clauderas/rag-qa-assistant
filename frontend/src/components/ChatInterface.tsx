/**
 * ChatInterface - Composant principal de l'interface de chat RAG
 * 
 * Ce composant gère l'interaction complète avec le système QA :
 * - Affichage de l'historique des messages (questions/réponses)
 * - Saisie et envoi des questions
 * - Appel à l'API backend POST /api/v1/ask
 * - Affichage des réponses avec sources et score de confiance
 * - Gestion des états de chargement et des erreurs
 * 
 * Utilise :
 * - React Hooks (useState, useRef, useEffect)
 * - Axios pour les appels API
 * - TailwindCSS pour le styling
 * - Lucide React pour les icônes
 */

import React, { useState, useRef, useEffect, useCallback } from 'react';
import axios, { AxiosError } from 'axios';
import { Send, Loader2, AlertCircle, FileText, ChevronDown, ChevronUp, Trash2, Bot } from 'lucide-react';
import type { ChatMessage, Source, AnswerResponse } from '../types';

// ============================================================================
// Configuration
// ============================================================================

/** URL de l'API backend */
const API_BASE_URL = '/api/v1';

/** Configuration Axios avec timeout */
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60000, // 60 secondes pour les requêtes longues
  headers: {
    'Content-Type': 'application/json',
  },
});

// ============================================================================
// Sous-composants
// ============================================================================

/**
 * Badge affichant le score de confiance avec code couleur
 */
const ConfidenceBadge: React.FC<{ score: number }> = ({ score }) => {
  const percentage = Math.round(score * 100);
  
  // Détermination de la couleur selon le score
  const getBadgeStyle = (): string => {
    if (score >= 0.8) return 'bg-green-100 text-green-800 border-green-200';
    if (score >= 0.5) return 'bg-yellow-100 text-yellow-800 border-yellow-200';
    return 'bg-red-100 text-red-800 border-red-200';
  };

  const getConfidenceLabel = (): string => {
    if (score >= 0.8) return 'Haute confiance';
    if (score >= 0.5) return 'Confiance moyenne';
    return 'Faible confiance';
  };

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-3 py-1 rounded-full text-xs font-medium border ${getBadgeStyle()}`}
      title={`Score de confiance : ${percentage}%`}
    >
      <span className={`w-1.5 h-1.5 rounded-full ${
        score >= 0.8 ? 'bg-green-500' : score >= 0.5 ? 'bg-yellow-500' : 'bg-red-500'
      }`} />
      {getConfidenceLabel()} • {percentage}%
    </span>
  );
};

/**
 * Panneau affichant les sources documentaires d'une réponse
 */
const SourcesPanel: React.FC<{ sources: Source[] }> = ({ sources }) => {
  const [isExpanded, setIsExpanded] = useState(false);

  if (!sources || sources.length === 0) return null;

  return (
    <div className="mt-3 border-t border-gray-200 pt-3">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-700 transition-colors"
      >
        <FileText className="w-4 h-4" />
        <span>{sources.length} source{sources.length > 1 ? 's' : ''} utilisée{sources.length > 1 ? 's' : ''}</span>
        {isExpanded ? (
          <ChevronUp className="w-4 h-4" />
        ) : (
          <ChevronDown className="w-4 h-4" />
        )}
      </button>

      {isExpanded && (
        <div className="mt-3 space-y-2">
          {sources.map((source, index) => (
            <div
              key={index}
              className="bg-white border border-gray-200 rounded-lg p-3 text-sm"
            >
              <div className="flex items-center justify-between mb-1">
                <span className="font-medium text-gray-700 truncate">
                  {source.document_name}
                </span>
                <span className="text-xs text-gray-400">
                  Pertinence : {Math.round(source.relevance_score * 100)}%
                </span>
              </div>
              <p className="text-gray-600 text-xs line-clamp-3">
                {source.content}
              </p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

/**
 * Message individuel dans le chat
 */
const MessageBubble: React.FC<{ message: ChatMessage }> = ({ message }) => {
  const isQuestion = message.type === 'question';
  const isError = message.type === 'error';

  return (
    <div className={`flex ${isQuestion ? 'justify-end' : 'justify-start'} animate-fadeIn`}>
      <div
        className={`
          max-w-[80%] lg:max-w-[70%] rounded-2xl px-5 py-3.5 shadow-sm
          ${isQuestion
            ? 'bg-primary-500 text-white rounded-br-md'
            : isError
              ? 'bg-red-50 text-red-800 border border-red-200 rounded-bl-md'
              : 'bg-white text-gray-800 border border-gray-200 rounded-bl-md'
          }
        `}
      >
        {/* Contenu du message */}
        <p className="whitespace-pre-wrap text-sm leading-relaxed">
          {isError && <AlertCircle className="inline w-4 h-4 mr-1.5 -mt-0.5" />}
          {message.content}
        </p>

        {/* Score de confiance pour les réponses */}
        {message.confidence_score !== undefined && !isError && (
          <div className="mt-2">
            <ConfidenceBadge score={message.confidence_score} />
          </div>
        )}

        {/* Sources pour les réponses */}
        {message.sources && message.sources.length > 0 && (
          <SourcesPanel sources={message.sources} />
        )}

        {/* Horodatage */}
        <p className={`text-xs mt-2 ${isQuestion ? 'text-primary-200' : 'text-gray-400'}`}>
          {new Date(message.timestamp).toLocaleTimeString('fr-FR', {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </p>
      </div>
    </div>
  );
};

/**
 * Indicateur de frappe (loading)
 */
const TypingIndicator: React.FC = () => (
  <div className="flex justify-start animate-fadeIn">
    <div className="bg-white border border-gray-200 rounded-2xl rounded-bl-md px-5 py-4 shadow-sm">
      <div className="flex items-center gap-1.5">
        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
        <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
      </div>
    </div>
  </div>
);

/**
 * Message de bienvenue affiché quand la conversation est vide
 */
const WelcomeMessage: React.FC = () => (
  <div className="flex items-center justify-center h-full">
    <div className="text-center max-w-md">
      <div className="mb-4 flex justify-center">
        <Bot className="w-14 h-14 text-primary-500" />
      </div>
      <h3 className="text-xl font-semibold text-gray-700 mb-2">
        Assistant RAG QA
      </h3>
      <p className="text-gray-500">
        Posez une question sur vos documents indexés.
        L'assistant utilisera uniquement les informations disponibles dans vos documents.
      </p>
      <div className="mt-4 flex flex-wrap justify-center gap-2">
        {[
          "Quel est le sujet principal ?",
          "Résume les points clés",
          "Quelles sont les conclusions ?",
        ].map((suggestion) => (
          <span
            key={suggestion}
            className="text-xs bg-gray-100 text-gray-600 px-3 py-1.5 rounded-full"
          >
            {suggestion}
          </span>
        ))}
      </div>
    </div>
  </div>
);

// ============================================================================
// Composant principal
// ============================================================================

/**
 * Interface de chat complète pour le système RAG QA
 * 
 * @example
 * ```tsx
 * <ChatInterface />
 * ```
 */
const ChatInterface: React.FC = () => {
  // ==========================================================================
  // États
  // ==========================================================================
  
  /** Historique des messages de la conversation */
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  
  /** Texte saisi par l'utilisateur */
  const [inputValue, setInputValue] = useState('');
  
  /** Indicateur de chargement (attente réponse API) */
  const [isLoading, setIsLoading] = useState(false);
  
  /** Message d'erreur éventuel */
  const [error, setError] = useState<string | null>(null);

  // ==========================================================================
  // Refs
  // ==========================================================================
  
  /** Référence vers la zone de saisie pour le focus automatique */
  const inputRef = useRef<HTMLInputElement>(null);
  
  /** Référence vers la fin des messages pour le scroll automatique */
  const messagesEndRef = useRef<HTMLDivElement>(null);

  // ==========================================================================
  // Effets
  // ==========================================================================
  
  /** Scroll automatique vers le bas quand de nouveaux messages arrivent */
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, isLoading]);

  /** Focus automatique sur le champ de saisie au montage */
  useEffect(() => {
    inputRef.current?.focus();
  }, []);

  // ==========================================================================
  // Handlers
  // ==========================================================================
  
  /**
   * Envoie une question à l'API et traite la réponse
   */
  const handleSendMessage = useCallback(async () => {
    const question = inputValue.trim();
    
    // Validation
    if (!question || isLoading) return;
    if (question.length < 3) {
      setError('La question doit contenir au moins 3 caractères.');
      return;
    }
    if (question.length > 500) {
      setError('La question ne doit pas dépasser 500 caractères.');
      return;
    }

    // Nettoyage
    setError(null);
    setInputValue('');
    setIsLoading(true);

    // Création du message question
    const questionMessage: ChatMessage = {
      id: `q-${Date.now()}`,
      type: 'question',
      content: question,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, questionMessage]);

    try {
      // Appel à l'API backend
      const { data } = await apiClient.post<AnswerResponse>('/ask', {
        question,
      });

      // Création du message réponse
      const answerMessage: ChatMessage = {
        id: `a-${Date.now()}`,
        type: 'answer',
        content: data.answer,
        sources: data.sources,
        confidence_score: data.confidence_score,
        timestamp: data.timestamp,
      };

      setMessages((prev) => [...prev, answerMessage]);
    } catch (err) {
      // Gestion des erreurs
      let errorMessage = 'Une erreur est survenue lors du traitement de votre question.';
      
      if (err instanceof AxiosError) {
        if (err.response?.status === 413) {
          errorMessage = 'Le document est trop volumineux pour être traité.';
        } else if (err.response?.status === 429) {
          errorMessage = 'Trop de requêtes. Veuillez patienter quelques instants.';
        } else if (err.response?.status === 500) {
          errorMessage = 'Erreur serveur. Veuillez réessayer plus tard.';
        } else if (err.code === 'ECONNABORTED') {
          errorMessage = 'La requête a pris trop de temps. Veuillez réessayer.';
        }
      }

      // Message d'erreur dans la conversation
      const errorChatMessage: ChatMessage = {
        id: `e-${Date.now()}`,
        type: 'error',
        content: errorMessage,
        timestamp: new Date().toISOString(),
      };

      setMessages((prev) => [...prev, errorChatMessage]);
    } finally {
      setIsLoading(false);
      inputRef.current?.focus();
    }
  }, [inputValue, isLoading]);

  /**
   * Gère la soumission du formulaire
   */
  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    handleSendMessage();
  };

  /**
   * Gère les raccourcis clavier
   */
  const handleKeyDown = (e: React.KeyboardEvent) => {
    // Envoyer avec Entrée (sans Shift pour le retour à la ligne)
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  /**
   * Efface l'historique de la conversation
   */
  const handleClearChat = () => {
    if (messages.length > 0 && window.confirm('Effacer toute la conversation ?')) {
      setMessages([]);
      setError(null);
      inputRef.current?.focus();
    }
  };

  // ==========================================================================
  // Rendu
  // ==========================================================================
  
  return (
    <div className="flex flex-col h-[calc(100vh-12rem)] bg-gray-50 rounded-xl border border-gray-200 overflow-hidden shadow-sm">
      {/* ======================================================================
          En-tête du chat
      ====================================================================== */}
      <div className="flex items-center justify-between px-6 py-4 bg-white border-b border-gray-200">
        <div>
          <h3 className="text-lg font-semibold text-gray-800">
            Chat avec vos documents
          </h3>
          <p className="text-xs text-gray-500 mt-0.5">
            Les réponses sont basées uniquement sur les documents indexés
          </p>
        </div>
        
        <div className="flex items-center gap-2">
          {messages.length > 0 && (
            <button
              onClick={handleClearChat}
              className="flex items-center gap-1.5 text-sm text-gray-400 hover:text-red-500 transition-colors px-3 py-1.5 rounded-lg hover:bg-red-50"
              title="Effacer la conversation"
            >
              <Trash2 className="w-4 h-4" />
              <span className="hidden sm:inline">Effacer</span>
            </button>
          )}
        </div>
      </div>

      {/* ======================================================================
          Zone des messages
      ====================================================================== */}
      <div className="flex-1 overflow-y-auto px-6 py-4 space-y-4 scrollbar-thin scrollbar-thumb-gray-300">
        {messages.length === 0 && !isLoading && <WelcomeMessage />}

        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}

        {isLoading && <TypingIndicator />}

        <div ref={messagesEndRef} />
      </div>

      {/* ======================================================================
          Zone de saisie
      ====================================================================== */}
      <form
        onSubmit={handleSubmit}
        className="border-t border-gray-200 bg-white px-4 py-4"
      >
        {/* Affichage de l'erreur */}
        {error && (
          <div className="mb-3 flex items-center gap-2 text-sm text-red-600 bg-red-50 px-4 py-2 rounded-lg">
            <AlertCircle className="w-4 h-4 flex-shrink-0" />
            <span>{error}</span>
            <button
              onClick={() => setError(null)}
              className="ml-auto text-red-400 hover:text-red-600"
            >
              ✕
            </button>
          </div>
        )}

        <div className="flex items-end gap-3">
          {/* Champ de saisie */}
          <div className="flex-1 relative">
            <input
              ref={inputRef}
              type="text"
              value={inputValue}
              onChange={(e) => {
                setInputValue(e.target.value);
                if (error) setError(null);
              }}
              onKeyDown={handleKeyDown}
              placeholder="Posez votre question sur vos documents..."
              disabled={isLoading}
              maxLength={500}
              className="w-full px-4 py-3 pr-16 border border-gray-300 rounded-xl 
                         focus:outline-none focus:ring-2 focus:ring-primary-500 focus:border-transparent
                         disabled:bg-gray-100 disabled:cursor-not-allowed
                         text-sm placeholder-gray-400 transition-shadow"
              aria-label="Saisissez votre question"
            />
            {/* Compteur de caractères */}
            <span className="absolute right-3 bottom-3 text-xs text-gray-400">
              {inputValue.length}/500
            </span>
          </div>

          {/* Bouton d'envoi */}
          <button
            type="submit"
            disabled={!inputValue.trim() || isLoading}
            className="flex-shrink-0 px-5 py-3 bg-primary-500 text-white rounded-xl
                       hover:bg-primary-600 active:bg-primary-700
                       disabled:opacity-50 disabled:cursor-not-allowed
                       transition-all duration-200 transform active:scale-95
                       focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2"
            aria-label="Envoyer la question"
          >
            {isLoading ? (
              <Loader2 className="w-5 h-5 animate-spin" />
            ) : (
              <Send className="w-5 h-5" />
            )}
          </button>
        </div>

        {/* Aide contextuelle */}
        <p className="text-xs text-gray-400 mt-2 text-center">
          Appuyez sur <kbd className="px-1.5 py-0.5 bg-gray-100 rounded text-xs">Entrée</kbd> pour envoyer
        </p>
      </form>
    </div>
  );
};

export default ChatInterface;
