# MiniHire AI

**Your Skills. Your Next Opportunity.**

An AI-powered resume analyzer and semantic job recommendation platform built to demonstrate real-world LLM integration, embeddings, semantic search, retrieval-augmented systems, and backend engineering.

---

## Table of Contents

1. [Project Overview](#1-project-overview)
2. [Main Features](#2-main-features)
3. [Technology Stack](#3-technology-stack)
4. [System Architecture](#4-system-architecture)
5. [Application Workflow](#5-application-workflow)
6. [Database Design](#6-database-design)
7. [API Endpoints](#7-api-endpoints)
8. [Installation](#8-installation)
9. [Environment Setup](#9-environment-setup)
10. [Running the Backend](#10-running-the-backend)
11. [Running the Frontend](#11-running-the-frontend)
12. [Seeding Sample Jobs](#12-seeding-sample-jobs)
13. [Running Tests](#13-running-tests)
14. [Docker Setup](#14-docker-setup)
15. [Known Limitations](#15-known-limitations)
16. [Future Improvements](#16-future-improvements)

---

## 1. Project Overview

MiniHire AI analyzes PDF resumes using Google Gemini, generates semantic embeddings with Sentence Transformers, performs vector similarity search with FAISS, and ranks job recommendations using a deterministic multi-factor scoring engine.

The scoring formula is transparent:

```
Final Score = (0.50 × semantic_similarity)
            + (0.35 × required_skill_coverage)
            + (0.15 × preferred_skill_coverage)
```

Gemini explains results but never invents scores — all scoring is deterministic and reproducible.

---

## 2. Main Features

| Feature | Description |
|---------|-------------|
| PDF Resume Parsing | PyMuPDF text extraction with error handling for encrypted, empty, and scanned PDFs |
| AI Resume Analysis | Google Gemini extracts structured candidate data with prompt injection protection |
| Semantic Embeddings | sentence-transformers/all-MiniLM-L6-v2 (384-dim, L2-normalized) |
| Vector Job Search | FAISS IndexFlatIP for cosine similarity search |
| Multi-Factor Scoring | Deterministic composite scoring with transparent breakdowns |
| Skill Gap Detection | Normalized skill matching with alias resolution |
| AI Explanations | Gemini explains pre-calculated scores, never invents them |
| AI Agent | Gemini function calling with 4 real tools |
| Dashboard | Real-time stats, skill charts (Recharts), and top matches |
| Modern Frontend | React + TypeScript + Tailwind CSS |

---

## 3. Technology Stack

### Backend
- **Python 3.11+**
- **FastAPI** — async REST API
- **SQLAlchemy 2.x** — ORM with Supabase/PostgreSQL
- **psycopg2-binary** — PostgreSQL driver
- **Pydantic 2.x** — request/response validation
- **Uvicorn** — ASGI server

### AI / ML
- **Google Gemini API** (`google-genai`) — structured extraction + explanations + function calling
- **Sentence Transformers** — `all-MiniLM-L6-v2` (384-dim embeddings)
- **FAISS** — in-memory vector similarity index
- **Scikit-learn** — available for evaluation utilities

### Document Processing
- **PyMuPDF** — PDF text extraction

### Frontend
- **React 18 + TypeScript**
- **Vite** — build tool
- **Tailwind CSS** — styling
- **Recharts** — data visualizations
- **Lucide React** — icons
- **Axios** — HTTP client
- **React Router v6** — routing

---

## 4. System Architecture

```mermaid
graph TB
    subgraph FE["Frontend (React + TypeScript)"]
        LP[Landing Page]
        DB[Dashboard]
        RU[Resume Upload]
        JR[Job Recommendations]
        JD[Job Detail + Match]
        AG[AI Agent Chat]
    end

    subgraph BE["Backend (FastAPI)"]
        API[REST API Layer]
        SVC[Service Layer]
        ORM[SQLAlchemy ORM]
    end

    subgraph AI["AI Services"]
        GEM[Gemini API]
        EMB[Sentence Transformers]
        FAISS[FAISS Index]
    end

    DB_SQ[(SQLite)]

    FE -->|HTTP/JSON| API
    API --> SVC
    SVC --> ORM
    ORM --> DB_SQ
    SVC --> GEM
    SVC --> EMB
    SVC --> FAISS
    FAISS -->|job embeddings| DB_SQ
```

---

## 5. Application Workflow

```mermaid
sequenceDiagram
    participant U as User
    participant FE as Frontend
    participant BE as FastAPI
    participant GEM as Gemini
    participant EMB as Embeddings
    participant VS as FAISS

    U->>FE: Upload PDF
    FE->>BE: POST /api/resume/upload
    BE->>BE: Validate PDF
    BE->>BE: Extract text (PyMuPDF)
    BE->>GEM: analyze_resume(text)
    GEM-->>BE: Structured JSON profile
    BE->>EMB: embed(profile_text)
    EMB-->>BE: 384-dim vector
    BE->>BE: Save to SQLite
    BE-->>FE: candidate_id + profile

    U->>FE: Request recommendations
    FE->>BE: GET /api/recommendations/{id}
    BE->>VS: search(candidate_embedding, k=20)
    VS-->>BE: [(job_id, semantic_sim), ...]
    BE->>BE: Score each job (deterministic)
    BE->>GEM: explain_match(profile, job, scores)
    GEM-->>BE: Natural language explanation
    BE-->>FE: Ranked jobs with scores + AI explanation
```

---

## 6. Database Design

```mermaid
erDiagram
    CANDIDATES {
        int id PK
        string full_name
        string email
        datetime created_at
    }
    RESUMES {
        int id PK
        int candidate_id FK
        string original_filename
        text extracted_text
        json parsed_data_json
        string file_hash
        json embedding_json
        datetime created_at
    }
    SKILLS {
        int id PK
        int candidate_id FK
        string skill_name
        string skill_category
        float confidence
    }
    JOBS {
        int id PK
        string title
        string company
        string location
        text description
        json required_skills_json
        json preferred_skills_json
        string experience_level
        string employment_type
        string application_url
        string source
        json embedding_json
        datetime created_at
    }
    CANDIDATE_PREFERENCES {
        int id PK
        int candidate_id FK
        json preferred_locations_json
        json preferred_roles_json
        string experience_level
    }
    JOB_MATCH_HISTORY {
        int id PK
        int candidate_id FK
        int job_id FK
        float semantic_score
        float skill_score
        float preferred_skill_score
        float final_score
        json analysis_json
        datetime created_at
    }

    CANDIDATES ||--o{ RESUMES : has
    CANDIDATES ||--o{ SKILLS : has
    CANDIDATES ||--o{ JOB_MATCH_HISTORY : has
    JOBS ||--o{ JOB_MATCH_HISTORY : referenced_in
```

---

## 7. API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/health` | System health, FAISS status, Gemini config |
| POST | `/api/resume/upload` | Upload PDF, extract, analyze |
| GET | `/api/resume/{id}` | Candidate profile |
| GET | `/api/resume/{id}/analysis` | Full analysis JSON |
| PUT | `/api/resume/{id}/profile` | Update extracted fields |
| GET | `/api/jobs` | List jobs (paginated, filtered) |
| GET | `/api/jobs/{id}` | Single job detail |
| POST | `/api/jobs/search` | Keyword + filter search |
| GET | `/api/recommendations/{id}` | Ranked AI recommendations |
| POST | `/api/recommendations/{id}/refresh` | Force recompute |
| POST | `/api/match/analyze` | Deep match for one job |
| GET | `/api/skills/{id}` | Candidate skills by category |
| POST | `/api/skills/gap-analysis` | Skill gap for a job |
| GET | `/api/dashboard/{id}` | Dashboard data |
| POST | `/api/agent/chat` | AI agent with function calling |

Full interactive documentation: `http://localhost:8000/docs`

---

## 8. Installation

### Prerequisites

- Python 3.11+ 
- Node.js 18+
- A Google Gemini API key (free tier available)

### Clone and setup

```bash
git clone <repo-url>
cd minihire-ai
```

### Backend setup

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
```

### Frontend setup

```bash
cd frontend
npm install
```

---

## 9. Environment Setup

```bash
# In backend/ directory:
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Supabase PostgreSQL — get from Supabase Dashboard → Project Settings → Database
DATABASE_URL=postgresql+psycopg2://postgres:[PASSWORD]@db.[PROJECT_REF].supabase.co:5432/postgres

SUPABASE_URL=https://your_project_ref.supabase.co
SUPABASE_ANON_KEY=your_supabase_anon_key

GEMINI_API_KEY=your_key_here
GEMINI_MODEL=gemini-1.5-flash
CORS_ORIGINS=http://localhost:5173
```

### Getting your Supabase DATABASE_URL

1. Go to [supabase.com](https://supabase.com) and create a free project
2. Navigate to **Project Settings → Database**
3. Under **Connection string**, select **URI** mode
4. Copy the URI — it looks like:  
   `postgresql://postgres:[YOUR-PASSWORD]@db.[PROJECT-REF].supabase.co:5432/postgres`
5. Prefix the driver: replace `postgresql://` with `postgresql+psycopg2://`
6. Paste into `DATABASE_URL` in your `.env`

> **Tip — use the Transaction pooler for fewer idle connections:**  
> Settings → Database → Connection pooling → Mode: Transaction  
> URI: `postgresql+psycopg2://postgres.[REF]:[PASSWORD]@aws-0-[REGION].pooler.supabase.com:6543/postgres`

### Getting a Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in and click **Create API key**
3. Paste into `GEMINI_API_KEY` in your `.env`

---

## 10. Running the Backend

```bash
cd backend
# Ensure venv is activated

# Start the server
uvicorn app.main:app --reload --port 8000

# Or with explicit Python
python -m uvicorn app.main:app --reload
```

API will be at: `http://localhost:8000`  
Swagger docs: `http://localhost:8000/docs`

---

## 11. Running the Frontend

```bash
cd frontend
npm run dev
```

Frontend will be at: `http://localhost:5173`

The Vite dev server proxies `/api` and `/health` requests to `http://localhost:8000`.

---

## 12. Seeding Sample Jobs

After starting the backend, run:

```bash
cd backend
# Ensure venv is activated
python scripts/seed_jobs.py
```

This seeds 20 realistic demo job listings with pre-generated embeddings and rebuilds the FAISS index. All companies are fictional and records are labelled `source="DEMO"`.

You can verify by visiting `http://localhost:8000/api/jobs`.

---

## 13. Running Tests

```bash
cd backend
# Ensure venv is activated

# Run all tests (except embedding tests which require model download)
python -m pytest tests/ --ignore=tests/test_embeddings.py -v

# Run all tests including embedding tests (downloads ~90MB model on first run)
python -m pytest tests/ -v

# Run specific test files
python -m pytest tests/test_matching.py -v
python -m pytest tests/test_vector_store.py -v
python -m pytest tests/test_api.py -v
```

Test coverage:
- ✅ Resume parsing (valid, invalid, empty, corrupted PDFs)
- ✅ File validation (extension, size, magic bytes)
- ✅ Vector store (build, search, nearest-neighbor, dimension validation)
- ✅ Matching engine (all scoring cases, weight redistribution, skill normalization)
- ✅ API endpoints (health, jobs, resume upload, skills, dashboard)
- ✅ Embedding service (shape, dtype, normalization, similarity ordering)

---

## 14. Docker Setup

```bash
# Copy and configure environment
cp backend/.env.example backend/.env
# Edit backend/.env with your GEMINI_API_KEY

# Build and run
docker-compose up --build

# Stop
docker-compose down
```

Services:
- Backend: `http://localhost:8000`
- Frontend dev server: `http://localhost:5173`

---

## 15. Known Limitations

| Limitation | Detail |
|-----------|--------|
| FAISS in-memory | Index is rebuilt from SQLite at every restart. For production, use a persistent vector DB (Qdrant, Weaviate, Pinecone). |
| SQLite | Not suitable for concurrent multi-process deployments. **Replaced with Supabase (PostgreSQL).** |
| Scanned PDFs | Image-only/scanned PDFs are not supported. OCR (e.g., Tesseract) would be needed. |
| Demo job data | All 20 job listings are fictional demo data, not real vacancies. |
| Gemini rate limits | Free tier has request limits. The app handles failures gracefully with fallback responses. |
| No authentication | No user auth system. Candidate ID stored in localStorage. Add JWT/OAuth for production. |
| Embedding model | First run downloads ~90MB model from HuggingFace. Subsequent runs are fast (cached). |

---

## 16. Future Improvements

- **Real job scraping** — Integrate LinkedIn/Indeed APIs for real job listings
- **OCR support** — Add Tesseract for scanned PDF resumes
- **User authentication** — JWT-based auth with user accounts
- **PostgreSQL** — Replace SQLite for production multi-user deployment
- **Persistent vector DB** — Qdrant or Weaviate for scalable vector search
- **Resume improvement agent** — Full agentic loop for resume editing suggestions
- **Job alerts** — Email notifications for new matching jobs
- **Multi-language support** — Resumes in languages other than English
- **Fine-tuned embeddings** — Domain-specific embedding model for job/resume matching
- **A/B testing framework** — Compare different scoring weights empirically

---

## Disclaimer

Match scores are compatibility estimates based on semantic similarity and skill overlap. They are **not** hiring probabilities or guarantees. All job listings are fictional demo data and do not represent real vacancies.
