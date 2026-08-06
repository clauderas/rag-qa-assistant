import { useState, useEffect, useCallback, useMemo } from 'react';
import { documentAPI } from '../services/api';
import type { Document } from '../types';
import toast from 'react-hot-toast';

export const useDocuments = () => {
  const [documents, setDocuments] = useState<Document[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchDocuments = useCallback(async () => {
    try {
      setLoading(true);
      const response = await documentAPI.list();
      setDocuments(response.documents);
      setError(null);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Erreur lors du chargement des documents';
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  }, []);

  const uploadDocument = useCallback(async (file: File) => {
    try {
      const response = await documentAPI.upload(file);
      toast.success(response.message);
      await fetchDocuments(); // Rafraîchir la liste
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Erreur lors de l\'upload';
      toast.error(message);
      throw err;
    }
  }, [fetchDocuments]);

  const deleteDocument = useCallback(async (id: string) => {
    try {
      const response = await documentAPI.delete(id);
      toast.success(response.message);
      await fetchDocuments(); // Rafraîchir la liste
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Erreur lors de la suppression';
      toast.error(message);
      throw err;
    }
  }, [fetchDocuments]);

  useEffect(() => {
    fetchDocuments();
  }, [fetchDocuments]);

  // Mémoïsation des documents pour éviter les re-renders inutiles
  const memoizedDocuments = useMemo(() => documents, [documents]);

  return {
    documents: memoizedDocuments,
    loading,
    error,
    uploadDocument,
    deleteDocument,
    refreshDocuments: fetchDocuments,
  };
};
