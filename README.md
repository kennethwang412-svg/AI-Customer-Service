# AI Customer Service System

An end-to-end intelligent customer service system for internal enterprise service scenarios. The project covers AI Q&A, knowledge base management, employee self-service conversations, human ticket collaboration, quality review, and operational dashboard analytics.

## Overview

This repository contains a complete full-stack application designed for internal service desks such as IT support and HR service operations. It provides:

- Role-based login and workspace routing
- Knowledge base document upload, parsing, chunking, and preview
- Employee chat sessions with retrieval-enhanced AI answers
- Human handoff and ticket collaboration for service agents
- Quality review workflow for resolved tickets
- Aggregated dashboard metrics and trend visualizations

## Core Features

### 1. Authentication and Role Context

- Login with account and password
- Role-aware landing pages
- Navigation and page access control by role

### 2. Knowledge Base Management

- Upload local Markdown documents
- Parse and split documents into chunks
- View document list, details, tags, and chunk previews
- Track processing status: processing / completed / failed

### 3. Employee Chat Workspace

- Create and switch chat sessions
- Send questions and receive AI answers
- Display source references and confidence-related context
- Show short-term and profile memory information

### 4. Retrieval and Answering Pipeline

- Intent recognition
- Clarification flow for ambiguous requests
- Retrieval from knowledge candidates
- Answer generation with supporting sources

### 5. Human Ticket Collaboration

- Transfer chat sessions to human support
- Create tickets from chat context
- Accept tickets, update status, and reply as an agent
- Show smart reply and classification suggestions

### 6. Quality Review

- Review resolved tickets
- Inspect ticket timeline and reply history
- View AI-generated quality suggestions
- Submit final manual score and review comment

### 7. Dashboard Aggregation

- KPI summary cards
- Ticket volume and AI direct-answer trend visualization
- Category comparison
- Low-confidence issue monitoring
- Status and quality score distribution

## Tech Stack

### Frontend

- Vue 3
- TypeScript
- Vite
- Vue Router
- Pinia
- Axios

### Backend

- Python 3.11+
- FastAPI
- SQLAlchemy Async
- SQLite
- Loguru
- Python Dotenv

### Shared / Internal Framework

- PyCore

## Project Structure

```text
.
├── frontend/              # Vue 3 client
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── router/
│   │   ├── services/
│   │   ├── stores/
│   │   └── utils/
├── backend/               # FastAPI server
│   ├── src/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   └── services/
├── pycore/                # Internal shared framework
└── .output/               # Product design and delivery artifacts
```

## Getting Started

### Prerequisites

- Node.js 18+
- Python 3.11+

### 1. Start the Backend

```bash
cd backend
pip install -r requirements.txt
python -m src.main
```

Backend default URL:

- `http://localhost:8000`
- API docs: `http://localhost:8000/docs`

### 2. Start the Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend default URL:

- `http://localhost:5173`

## Environment Variables

### Frontend

Create `frontend/.env`:

```env
VITE_API_BASE_URL=/api
```

### Backend

Create `backend/.env`:

```env
DATABASE_URL=sqlite+aiosqlite:///./app.db
HOST=0.0.0.0
PORT=8000
DEBUG=true
CORS_ORIGINS=["http://localhost:5173"]

DASHSCOPE_API_KEY=
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
LLM_MODEL_NAME=qwen-plus-latest
EMBEDDING_MODEL_NAME=text-embedding-v4
RERANK_MODEL_NAME=gte-rerank

QA_DIRECT_THRESHOLD=0.8
CLARIFICATION_MAX_ROUNDS=2
```

## Demo Accounts

All demo accounts use the same password:

- Password: `password`

Available accounts:

- Employee: `employee@company.com`
- Agent: `agent@company.com`
- Quality reviewer: `quality@company.com`
- Admin: `admin@company.com`

## Main Pages

- `/login` - Login page
- `/employee` - Employee workspace
- `/agent` - Agent workspace
- `/quality` - Quality review page
- `/knowledge` - Knowledge base page
- `/dashboard` - Dashboard page

## Current Status

- Full feature development completed
- User acceptance testing completed
- Knowledge base and dashboard are connected to real backend data
- Main user-facing mock labels have been removed

## Notes

- The backend uses SQLite by default for lightweight local deployment.
- Some internal product design files are kept under `.output/` for reference and delivery records.

## License

This project is currently for internal or private use unless a separate license is provided.
