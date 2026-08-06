# System Architecture

## Component Diagram

```
                           Internet
                              ▲
                              │
                    ┌─────────▼─────────┐
                    │  FastAPI + Uvicorn│ ◄─── Port 8000
                    │  (API Server)     │
                    └────────┬──────────┘
                             │
           ┌─────────────────┼─────────────────┐
           │                 │                 │
      ┌────▼────┐   ┌────────▼────────┐  ┌───▼─────┐
      │ SQLite  │   │  LangChain      │  │ File    │
      │Database │   │  LLM Pipeline   │  │ Handler │
      └─────────┘   └────────┬────────┘  └─────────┘
                             │
                    ┌────────▼────────┐
                    │  OpenAI API     │
                    │  (GPT-4)        │
                    └─────────────────┘
```

## Request Flow

```
1. Client uploads resume (PDF/TXT)
                    ▼
2. FastAPI receives file
                    ▼
3. File Handler extracts text
                    ▼
4. Resume stored in SQLite
                    ▼
5. Client creates job description
                    ▼
6. Job stored in SQLite
                    ▼
7. Client requests analysis
                    ▼
8. Analysis Service triggers LangChain
                    ▼
9. Chain calls OpenAI 3 times:
   a) Extract resume skills
   b) Extract job requirements
   c) Perform matching analysis
                    ▼
10. Results aggregated
                    ▼
11. Results stored in SQLite
                    ▼
12. JSON response returned to client
```

## Database Schema

```
Resumes Table
├── id (PK)
├── filename
├── content (TEXT)
└── created_at

JobDescriptions Table
├── id (PK)
├── title
├── description (TEXT)
└── created_at

AnalysisResults Table
├── id (PK)
├── resume_id (FK)
├── job_id (FK)
├── match_score (0-100)
├── matching_skills (JSON)
├── skill_gaps (JSON)
├── improvement_suggestions (JSON)
├── experience_relevance (TEXT)
└── created_at
```

## Tech Stack Justification

| Component             | Technology   | Why                                              |
| --------------------- | ------------ | ------------------------------------------------ |
| **Web Framework**     | FastAPI      | Modern, fast, auto-documentation, async support  |
| **LLM Orchestration** | LangChain    | Handles prompt engineering, chaining, API calls  |
| **LLM Provider**      | OpenAI GPT-4 | State-of-art reasoning, understanding context    |
| **Database**          | SQLite       | Lightweight, no server setup, perfect for MVP    |
| **ORM**               | SQLAlchemy   | Type-safe, pythonic, supports multiple databases |
| **File Processing**   | pdfplumber   | Reliable PDF text extraction                     |
| **Deployment**        | Railway.app  | One-click deploy, free tier, built for Python    |
| **Testing**           | pytest       | Industry standard, simple, powerful              |
