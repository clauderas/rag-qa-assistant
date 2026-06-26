import React from 'react';
import ChatInterface from '../components/ChatInterface';

const Chat: React.FC = () => {
  return (
    <div className="space-y-8">
      <div>
        <h1 className="text-3xl font-bold text-gray-800">Chat IA</h1>
        <p className="text-gray-600 mt-2">
          Posez des questions sur vos documents et obtenez des réponses précises
        </p>
      </div>

      <ChatInterface />
    </div>
  );
};

export default Chat;
