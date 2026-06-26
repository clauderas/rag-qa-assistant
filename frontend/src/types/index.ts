/**
 * Types globaux pour l'application RAG QA Assistant
 * 
 * Ce fichier centralise toutes les définitions de types TypeScript
 * utilisées dans l'application frontend pour garantir la cohérence
 * des données échangées avec l'API backend.
 */

// ============================================================================
// Types pour les Documents
// ============================================================================

/** Statuts possibles d'un document dans le pipeline de traitement */
export type DocumentStatus = 'uploading' | 'processing' | 'ready' | 'error' | 'deleted';

/** Types de documents supportés par le système */
export type DocumentType = 'pdf' | 'docx' | 'txt';

/** Représentation complète d'un document indexé */
export interface Document {
  /** Identifiant unique du document */
  id: string;
  /** Nom du fichier stocké sur le serveur */
  filename: string;
  /** Nom original du fichier uploadé */
  original_filename: string;
  /** Type de document (extension) */
  file_type: DocumentType;
  /** Taille du fichier en octets */
  file_size: number;
  /** Nombre de chunks générés */
  chunks_count: number;
  /** État actuel du traitement */
  status: DocumentStatus;
  /** Date de création */
  created_at: string;
  /** Date de dernière modification */
  updated_at: string;
  /** Message d'erreur si le statut est 'error' */
  error_message?: string;
}

/** Réponse de l'API pour la liste des documents */
export interface DocumentListResponse {
  /** Liste des documents */
  documents: Document[];
  /** Nombre total de documents */
  total: number;
  /** Page actuelle (pagination) */
  page: number;
  /** Nombre d'éléments par page */
  page_size: number;
}

/** Réponse après un upload réussi */
export interface UploadResponse {
  /** Message de confirmation */
  message: string;
  /** ID du document créé */
  document_id: string;
  /** Nom du fichier stocké */
  filename: string;
}

/** Réponse après une suppression */
export interface DeleteResponse {
  /** Message de confirmation */
  message: string;
  /** ID du document supprimé */
  document_id: string;
}

// ============================================================================
// Types pour le Question-Réponse (QA)
// ============================================================================

/** Requête de question envoyée à l'API */
export interface QuestionRequest {
  /** Question en langage naturel (3-500 caractères) */
  question: string;
}

/** Source d'information utilisée pour générer la réponse */
export interface Source {
  /** Contenu du chunk source (tronqué pour l'affichage) */
  content: string;
  /** Nom du document d'origine */
  document_name: string;
  /** Index du chunk dans le document */
  chunk_index: number;
  /** Score de pertinence sémantique (0-1) */
  relevance_score: number;
}

/** Réponse complète du système QA */
export interface AnswerResponse {
  /** Réponse générée par le LLM */
  answer: string;
  /** Sources documentaires utilisées */
  sources: Source[];
  /** Score de confiance global (0-1) */
  confidence_score: number;
  /** Temps de traitement en secondes */
  processing_time: number;
  /** Horodatage de la réponse */
  timestamp: string;
}

// ============================================================================
// Types pour l'interface de Chat
// ============================================================================

/** Type de message dans la conversation */
export type MessageType = 'question' | 'answer' | 'error';

/** Message dans l'historique de conversation */
export interface ChatMessage {
  /** Identifiant unique du message */
  id: string;
  /** Type de message (question ou réponse) */
  type: MessageType;
  /** Contenu textuel du message */
  content: string;
  /** Sources pour les messages de type réponse */
  sources?: Source[];
  /** Score de confiance pour les réponses */
  confidence_score?: number;
  /** Horodatage du message */
  timestamp: string;
}

// ============================================================================
// Types pour l'état de santé du système
// ============================================================================

/** État de santé du système backend */
export interface HealthStatus {
  /** État global (healthy, degraded, unhealthy) */
  status: 'healthy' | 'degraded' | 'unhealthy';
  /** Version de l'application */
  version: string;
  /** Nombre de vecteurs dans la base */
  vector_store_size: number;
  /** Nombre de documents indexés */
  documents_count: number;
  /** État de la connexion à l'API Groq */
  groq_api_status: boolean;
}

// ============================================================================
// Types génériques pour les réponses API
// ============================================================================

/** Réponse API générique avec gestion d'erreur */
export interface ApiResponse<T> {
  /** Données de la réponse */
  data: T;
  /** Message informatif */
  message?: string;
  /** Indicateur de succès */
  success: boolean;
  /** Détails de l'erreur si présents */
  error?: {
    /** Code d'erreur */
    code: string;
    /** Message d'erreur détaillé */
    message: string;
  };
}

/** Statistiques du dashboard */
export interface DashboardStats {
  /** Nombre de documents */
  documentsCount: number;
  /** Taille de la base vectorielle */
  vectorStoreSize: number;
  /** État de l'API Groq */
  groqStatus: boolean;
  /** Version de l'application */
  version: string;
}

// ============================================================================
// Types pour les composants UI
// ============================================================================

/** Props pour le composant de badge de confiance */
export interface ConfidenceBadgeProps {
  /** Score de confiance entre 0 et 1 */
  score: number;
  /** Taille du badge */
  size?: 'sm' | 'md' | 'lg';
}

/** Props pour le composant d'upload de document */
export interface DocumentUploadProps {
  /** Callback appelé lors de la sélection d'un fichier */
  onUpload: (file: File) => Promise<void>;
  /** Désactiver l'upload */
  disabled?: boolean;
  /** Message d'erreur à afficher */
  error?: string;
}
