# Idea Validator

A simple, fast business idea validation platform.

## Purpose

Validate business ideas through:
- Problem-Solution fit
- Market research
- Competition analysis
- Technical feasibility
- Financial viability
- Risk assessment

## Architecture

```
Frontend (Next.js) → API (FastAPI) → Analysis Modules → Database (SQLite)
```

## Getting Started

```bash
# Backend
cd backend
pip install -r requirements.txt
uvicorn main:app --reload

# Frontend
cd frontend
npm install
npm run dev
```

## Modules

1. **Assumptions** — Extract and classify business assumptions
2. **Market Research** — Competitor analysis via web search
3. **Technical** — Feasibility assessment (tech stack, complexity)
4. **Financial** — Unit economics, profitability, pricing
5. **Risk** — Identify risks and mitigation strategies
6. **Reports** — Generate structured validation reports

## Data Models

```typescript
interface BusinessIdea {
  id: string;
  title: string;
  problem: string;
  solution: string;
  target_market: string;
  assumptions: string[];
  revenue_model: string;
  competitive_landscape: string[];
}

interface Analysis {
  id: string;
  idea_id: string;
  module: 'assumptions' | 'market' | 'technical' | 'financial' | 'risk';
  result: any;
  confidence: number;
  created_at: string;
}
```

## API

```
POST /api/ideas        - Upload idea
GET  /api/ideas/:id    - Get idea
POST /api/analyses/:id - Run analysis
GET  /api/analyses/:id    - Get analysis results
```

## Tech Stack

- **Backend:** Python 3.11, FastAPI, SQLite
- **Frontend:** Next.js 15, TypeScript, Tailwind, shadcn/ui
- **Database:** SQLite (with PostgreSQL migration path)

---

*Simple, fast, accurate business idea validation.*
