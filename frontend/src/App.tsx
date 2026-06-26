/**
 * App.tsx - Point d'entrée principal de l'application React
 * 
 * Configuration du routage et de la structure globale de l'application.
 * Utilise React Router v6 pour la navigation entre les pages.
 * 
 * Structure :
 * - Layout principal avec sidebar
 * - Routes vers les pages : Dashboard, Documents, Chat
 * - Gestion des notifications toast
 */

import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Toaster } from 'react-hot-toast';

// Composants
import Layout from './components/Layout';

// Pages (lazy loading pour optimisation)
import Dashboard from './pages/Dashboard';
import Documents from './pages/Documents';
import Chat from './pages/Chat';

/**
 * Configuration du composant Toaster pour les notifications
 */
const toastOptions = {
  duration: 4000,
  position: 'top-right' as const,
  style: {
    borderRadius: '12px',
    background: '#1f2937',
    color: '#f9fafb',
    fontSize: '14px',
    padding: '12px 16px',
  },
  success: {
    iconTheme: {
      primary: '#10b981',
      secondary: '#f9fafb',
    },
  },
  error: {
    iconTheme: {
      primary: '#ef4444',
      secondary: '#f9fafb',
    },
  },
};

/**
 * Composant racine de l'application
 * 
 * Configure le routeur et les routes principales.
 * Le Layout englobe toutes les routes pour une navigation cohérente.
 */
const App: React.FC = () => {
  return (
    <BrowserRouter>
      {/* Système de notifications toast */}
      <Toaster
        position={toastOptions.position}
        toastOptions={{
          duration: toastOptions.duration,
          style: toastOptions.style,
          success: toastOptions.success,
          error: toastOptions.error,
        }}
      />

      {/* Définition des routes */}
      <Routes>
        {/* Route racine avec layout */}
        <Route path="/" element={<Layout />}>
          {/* Redirection par défaut vers le dashboard */}
          <Route index element={<Navigate to="/dashboard" replace />} />
          
          {/* Page Dashboard - Vue d'ensemble du système */}
          <Route path="dashboard" element={<Dashboard />} />
          
          {/* Page Documents - Gestion des documents */}
          <Route path="documents" element={<Documents />} />
          
          {/* Page Chat - Interface de question-réponse */}
          <Route path="chat" element={<Chat />} />
          
          {/* Route 404 - Page non trouvée */}
          <Route
            path="*"
            element={
              <div className="flex items-center justify-center h-96">
                <div className="text-center">
                  <h1 className="text-6xl font-bold text-gray-300 mb-4">404</h1>
                  <p className="text-xl text-gray-500 mb-6">Page non trouvée</p>
                  <a
                    href="/dashboard"
                    className="text-primary-500 hover:text-primary-600 underline"
                  >
                    Retour au dashboard
                  </a>
                </div>
              </div>
            }
          />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};

export default App;
