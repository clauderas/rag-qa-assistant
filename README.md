# 🚀 RAG QA Assistant

Système de Question-Réponse basé sur la génération augmentée par récupération (RAG).

## ✨ Fonctionnalités

- 📄 Upload de documents (PDF, DOCX, TXT)
- 🔍 Recherche sémantique avec FAISS
- 🤖 Réponses générées par LLaMA 3 via Groq
- 📊 Interface moderne avec React et TailwindCSS
- 🐳 Dockerisé pour un déploiement facile

## 🛠️ Stack Technique

### Backend
- FastAPI, LangChain, FAISS, Sentence Transformers, Groq API

### Frontend
- React, TypeScript, Vite, TailwindCSS

## 🚀 Démarrage rapide

### Prérequis
- Python 3.12+
- Node.js 18+
- Clé API Groq ([console.groq.com](https://console.groq.com))

### 1. Configuration

```bash
cp backend/.env.example backend/.env
# Éditer backend/.env et renseigner GROQ_API_KEY
```

### 2. Backend (local)

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. Frontend (local)

```bash
cd frontend
npm install
npm run dev
```

Ouvrir [http://localhost:3000](http://localhost:3000) — le proxy Vite redirige `/api` vers le backend.

### 4. Docker (production)

```bash
# Depuis la racine du projet
export GROQ_API_KEY=votre_cle_groq
docker-compose up --build
```

- Frontend : [http://localhost:3000](http://localhost:3000)
- Backend API : [http://localhost:8000](http://localhost:8000)
- Swagger : [http://localhost:8000/docs](http://localhost:8000/docs)

## 📡 Endpoints API

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/api/v1/upload` | Upload document |
| GET | `/api/v1/documents` | Liste documents |
| DELETE | `/api/v1/documents/{id}` | Supprimer document |
| POST | `/api/v1/ask` | Question RAG |
| GET | `/api/v1/health` | État du système |

## 📁 Structure

```
rag-qa-assistant/
├── backend/          # API FastAPI + pipeline RAG
├── frontend/         # Interface React
└── docker-compose.yml
```
