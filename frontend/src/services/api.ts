import axios from 'axios';
import type { 
  Document, 
  QuestionRequest, 
  AnswerResponse, 
  HealthStatus 
} from '../types';

const API_BASE_URL = '/api/v1';

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// API Documents
export const documentAPI = {
  upload: async (file: File) => {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await api.post('/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },

  list: async (): Promise<{ documents: Document[], total: number }> => {
    const response = await api.get('/documents');
    return response.data;
  },

  delete: async (id: string) => {
    const response = await api.delete(`/documents/${id}`);
    return response.data;
  },
};

// API QA
export const qaAPI = {
  ask: async (request: QuestionRequest): Promise<AnswerResponse> => {
    const response = await api.post('/ask', request);
    return response.data;
  },
};

// API Health
export const healthAPI = {
  check: async (): Promise<HealthStatus> => {
    const response = await api.get('/health');
    return response.data;
  },
};
