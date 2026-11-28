# RAG Text-to-SQL Studio

RAG Text-to-SQL Studio is a full-stack conversational data assistant that lets you upload CSV or XLSX files, automatically infer schema and relationships, ask natural-language questions, and receive SQL-backed answers — with clarification handling when a question is ambiguous.

The project combines a **Vite + React** frontend with a **FastAPI** backend and **PostgreSQL**. It uses a retrieval-augmented generation (RAG) pattern where schema context and relationship information are gathered from uploaded datasets and used to build, validate, and execute text-to-SQL queries.

---

## Features

- Multi-file CSV/XLSX upload support
- Automatic schema detection and relationship discovery
- Dataset panel with schema and relationship visualization
- Natural-language query workspace
- RAG-powered schema-aware SQL generation
- SQL validation before execution
- Conversational clarification flow for ambiguous queries
- Session persistence across browser reloads

---

## How It Works

1. Upload one or more CSV or XLSX files.
2. The backend ingests the data into PostgreSQL and detects schema and relationships.
3. Ask a natural-language question (e.g., "Show total revenue by department").
4. The LLM retrieves relevant schema context via RAG, generates SQL, and validates it.
5. If the question is ambiguous, a clarification is requested before proceeding.
6. View the final answer, result table, and generated SQL.

---

## Repository Structure

```text
.
├── backend/                     # FastAPI backend
│   ├── api/                     # HTTP routes and response schemas
│   ├── database/                # PostgreSQL connection and query execution
│   ├── ingestion/               # File loading, multi-file ingestion, schema detection
│   ├── llm/                     # LLM model abstraction (Google, Groq, HuggingFace)
│   ├── rag/                     # Vector store and RAG retrieval helpers
│   ├── schema/                  # Schema extraction and relationship detection
│   ├── text_to_sql/             # Prompt building and SQL generation context
│   ├── validation/              # SQL validation and execution safety checks
│   └── workflow/                # Conversation state, graph, and query engine
├── frontend/                    # Vite + React frontend
│   ├── src/
│   │   ├── components/          # UI components (Upload, Dataset, Query, Result, etc.)
│   │   ├── services/api.js      # API client for backend communication
│   │   ├── styles/theme.css     # Application styles
│   │   └── App.jsx              # Main application shell
│   └── nginx.conf               # Nginx config for Docker deployment
├── Dockerfile.backend           # Multi-stage Docker build for the backend
├── Dockerfile.frontend          # Multi-stage Docker build for the frontend
├── docker-compose.yml           # Orchestrates all services (Postgres + Backend + Frontend)
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment variable template
└── README.md
```

---

## Quick Start with Docker (Recommended)

The repository includes `database/init.sql`, which creates the PostgreSQL `system` schema and metadata tables required by the backend.

The fastest way to run everything — no Python, Node, or PostgreSQL setup needed.

### Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running

### Steps

```bash
# 1. Clone the repository
git clone https://github.com/jshnpreetsinghz/rag-text-to-sql.git
cd rag-text-to-sql

# 2. Create your environment file from the template
cp .env.example .env
# Edit .env and fill in your API keys (at least one LLM provider required)

# 3. Start all services
docker compose up --build

# 4. Open the app
#    Frontend  → http://localhost:5173
#    API Docs  → http://localhost:8000/docs
```

To stop:
```bash
docker compose down       # stop containers (data preserved)
docker compose down -v    # stop + wipe database (fresh start)
```

On the first start, PostgreSQL automatically runs `database/init.sql`. If the `postgres_data` volume already existed before this file was added, apply it manually:

```powershell
Get-Content database/init.sql | docker compose exec -T postgres psql -U postgres -d rag_text_to_sql
```

---

## Local Development Setup (Without Docker)

### 1. Clone the repository

```bash
git clone https://github.com/jshnpreetsinghz/rag-text-to-sql.git
cd rag-text-to-sql
```

### 2. Set up Python environment

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

```bash
cp .env.example .env
```

On Windows PowerShell, use:

```powershell
copy .env.example .env
```

Edit `.env` and set:

| Variable | Description |
|---|---|
| `POSTGRES_HOST` | `localhost` for local dev, `postgres` for Docker |
| `POSTGRES_PORT` | Default `5432` |
| `POSTGRES_DB` | Default `rag_text_to_sql` |
| `POSTGRES_USER` | Default `postgres` |
| `POSTGRES_PASSWORD` | Your database password |
| `LLM_PROVIDER` | `groq` or `gemini` |
| `GOOGLE_API_KEY` | [Get from Google AI Studio](https://aistudio.google.com/app/apikey) |
| `GROQ_API_KEY` | [Get from Groq Console](https://console.groq.com/keys) |

At least one LLM provider API key is required. The default provider is `groq`; set `LLM_PROVIDER=gemini` to use Google Gemini.

### 5. Start PostgreSQL

Option A — Use Docker for just the database:
```bash
docker compose up -d postgres
```

On a fresh PostgreSQL volume, `database/init.sql` automatically creates the required `system` schema and metadata tables. If PostgreSQL was already initialized before this file was added, apply it manually:

```powershell
Get-Content database/init.sql | docker compose exec -T postgres psql -U postgres -d rag_text_to_sql
```

Option B — Use your own local PostgreSQL instance.

### 6. Start the backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

API available at: http://localhost:8000  
Swagger docs at: http://localhost:8000/docs  
Health check: `GET /api/health`

### 7. Start the frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend available at: http://localhost:5173

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite |
| Backend | FastAPI, Python |
| Database | PostgreSQL |
| LLM Providers | Google Gemini, Groq, HuggingFace |
| RAG | LangChain, FAISS, Sentence Transformers |
| Workflow | LangGraph |
| Containerization | Docker, Docker Compose |

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Root status check |
| `GET` | `/api/health` | Database health check |
| `POST` | `/api/datasets/upload` | Upload CSV/XLSX files |
| `GET` | `/api/datasets/{id}/schema` | Get dataset schema |
| `POST` | `/api/query` | Start a new query conversation |
| `POST` | `/api/query/continue` | Continue with clarification answer |

---

## Testing

```bash
# Run the ingestion smoke script (requires data/uploads/test_dataset.csv)
python -m backend.ingestion.test_ingestion

# Run pytest when test functions are added
pytest
```

---

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Commit your changes (`git commit -m 'Add my feature'`)
4. Push to the branch (`git push origin feature/my-feature`)
5. Open a Pull Request

Keep generated folders (`node_modules/`, `dist/`, `__pycache__/`) out of version control — `.gitignore` handles this.

---

## License

This project is open source. See the repository for license details.
