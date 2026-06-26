import React from 'react';
import { NavLink } from 'react-router-dom';
import { 
  LayoutDashboard, 
  FileText, 
  MessageSquare,
  Bot
} from 'lucide-react';

const Sidebar: React.FC = () => {
  const linkClass = ({ isActive }: { isActive: boolean }) =>
    `flex items-center space-x-3 px-4 py-3 rounded-lg transition-colors ${
      isActive 
        ? 'bg-primary-500 text-white' 
        : 'text-gray-600 hover:bg-gray-100'
    }`;

  return (
    <aside className="relative w-64 bg-white border-r border-gray-200 flex flex-col min-h-screen">
      <div className="p-6">
        <div className="flex items-center space-x-3 mb-8">
          <Bot className="w-8 h-8 text-primary-500" />
          <div>
            <h1 className="text-xl font-bold text-gray-800">RAG QA</h1>
            <p className="text-xs text-gray-500">Assistant IA</p>
          </div>
        </div>

        <nav className="space-y-2">
          <NavLink to="/" className={linkClass} end>
            <LayoutDashboard className="w-5 h-5" />
            <span>Dashboard</span>
          </NavLink>

          <NavLink to="/documents" className={linkClass}>
            <FileText className="w-5 h-5" />
            <span>Documents</span>
          </NavLink>

          <NavLink to="/chat" className={linkClass}>
            <MessageSquare className="w-5 h-5" />
            <span>Chat IA</span>
          </NavLink>
        </nav>
      </div>

      <div className="mt-auto p-6 border-t border-gray-200">
        <p className="text-xs text-gray-500">
          Propulsé par LLaMA 3 & FAISS
        </p>
      </div>
    </aside>
  );
};

export default Sidebar;
