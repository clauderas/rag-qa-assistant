import React, { useState, useEffect } from 'react';
import { FileText, Database, Activity, Zap } from 'lucide-react';
import { healthAPI } from '../services/api';
import { useDocuments } from '../hooks/useDocuments';
import type { HealthStatus } from '../types';

const Dashboard: React.FC = () => {
  const { documents } = useDocuments();
  const [health, setHealth] = useState<HealthStatus | null>(null);

  useEffect(() => {
    const fetchHealth = async () => {
      try {
        const status = await healthAPI.check();
        setHealth(status);
      } catch (err) {
        console.error('Erreur health check:', err);
      }
    };

    fetchHealth();
    const interval = setInterval(fetchHealth, 30000);
    return () => clearInterval(interval);
  }, []);

  const stats = [
    {
      label: 'Documents',
      value: documents.length,
      icon: FileText,
      color: 'text-blue-500',
      bgColor: 'bg-blue-50',
    },
    {
      label: 'Vecteurs',
      value: health?.vector_store_size || 0,
      icon: Database,
      color: 'text-green-500',
      bgColor: 'bg-green-50',
    },
    {
      label: 'État Groq',
      value: health?.groq_api_status ? 'Connecté' : 'Déconnecté',
      icon: Activity,
      color: health?.groq_api_status ? 'text-green-500' : 'text-red-500',
      bgColor: health?.groq_api_status ? 'bg-green-50' : 'bg-red-50',
    },
    {
      label: 'Version',
      value: health?.version || 'N/A',
      icon: Zap,
      color: 'text-purple-500',
      bgColor: 'bg-purple-50',
    },
  ];

  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-800">Dashboard</h1>
        <p className="text-gray-600 mt-2">Vue d'ensemble du système RAG</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {stats.map((stat, index) => (
          <div
            key={index}
            className="bg-white rounded-xl shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow"
          >
            <div className="flex items-center space-x-4">
              <div className={`p-3 rounded-lg ${stat.bgColor}`}>
                <stat.icon className={`w-6 h-6 ${stat.color}`} />
              </div>
              <div>
                <p className="text-sm text-gray-500">{stat.label}</p>
                <p className="text-2xl font-bold text-gray-800">{stat.value}</p>
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-xl shadow-sm border border-gray-200 p-6">
        <h2 className="text-xl font-semibold text-gray-800 mb-4">État du système</h2>
        {health && (
          <div className="space-y-3">
            <div className="flex items-center space-x-2">
              <div className={`w-3 h-3 rounded-full ${health.status === 'healthy' ? 'bg-green-500' : 'bg-yellow-500'}`} />
              <span className="text-gray-700">
                Statut: <span className="font-medium">{health.status === 'healthy' ? 'Opérationnel' : 'Dégradé'}</span>
              </span>
            </div>
            <p className="text-sm text-gray-500">
              Base vectorielle: {health.vector_store_size} vecteurs • 
              Documents: {health.documents_count} • 
              Groq API: {health.groq_api_status ? '✅' : '❌'}
            </p>
          </div>
        )}
      </div>
    </div>
  );
};

export default Dashboard;
