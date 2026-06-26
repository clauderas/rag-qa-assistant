import React from 'react';

interface ConfidenceBadgeProps {
  score: number;
}

const ConfidenceBadge: React.FC<ConfidenceBadgeProps> = ({ score }) => {
  const percentage = (score * 100).toFixed(1);
  
  const getColor = () => {
    if (score >= 0.8) return 'bg-green-100 text-green-800';
    if (score >= 0.5) return 'bg-yellow-100 text-yellow-800';
    return 'bg-red-100 text-red-800';
  };

  const getLabel = () => {
    if (score >= 0.8) return 'Haute confiance';
    if (score >= 0.5) return 'Confiance moyenne';
    return 'Faible confiance';
  };

  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${getColor()}`}>
      {getLabel()} • {percentage}%
    </span>
  );
};

export default ConfidenceBadge;
