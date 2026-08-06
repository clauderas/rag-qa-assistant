import { useState, useCallback, useMemo } from 'react';
import { qaAPI } from '../services/api';
import type { ChatMessage, AnswerResponse } from '../types';
import toast from 'react-hot-toast';

export const useChat = () => {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);

  const sendMessage = useCallback(async (question: string) => {
    if (!question.trim()) return;

    // Ajouter la question
    const questionMessage: ChatMessage = {
      id: Date.now().toString(),
      type: 'question',
      content: question,
      timestamp: new Date().toISOString(),
    };

    setMessages(prev => [...prev, questionMessage]);
    setLoading(true);

    try {
      const response: AnswerResponse = await qaAPI.ask({ question });

      // Ajouter la réponse
      const answerMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        type: 'answer',
        content: response.answer,
        sources: response.sources,
        confidence_score: response.confidence_score,
        timestamp: response.timestamp,
      };

      setMessages(prev => [...prev, answerMessage]);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Erreur lors de la question';
      toast.error(message);
      
      // Message d'erreur
      const errorMessage: ChatMessage = {
        id: (Date.now() + 1).toString(),
        type: 'answer',
        content: 'Désolé, une erreur est survenue lors du traitement de votre question.',
        timestamp: new Date().toISOString(),
      };
      
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  }, []);

  const clearChat = useCallback(() => {
    setMessages([]);
  }, []);

  // Mémoïsation des messages pour éviter les re-renders inutiles
  const memoizedMessages = useMemo(() => messages, [messages]);

  return {
    messages: memoizedMessages,
    loading,
    sendMessage,
    clearChat,
  };
};
