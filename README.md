# RAG Text-to-SQL Studio

RAG Text-to-SQL Studio is a full-stack conversational data assistant that lets a user upload CSV or XLSX files, infer schema relationships, ask natural-language questions, and receive SQL-backed answers with clarification handling when a question is ambiguous.

The project combines a Vite + React frontend with a FastAPI backend and a PostgreSQL-backed schema/data workflow. It is designed around a retrieval-augmented generation pattern where schema context and relationship information are gathered from uploaded datasets and then used to build and validate text-to-SQL flows.

## What the project does

The core product flow is:

1. Upload one or more CSV/XLSX files.
2. Persist them in the upload directory and store dataset metadata.
3. Detect the incoming schema and relationships.
4. Build a schema context for the question-answering workflow.
5. Ask a user question through the UI.
6. Use the LLM plus retrieval and validation layers to produce SQL and a natural-language answer.
7. If the question is underspecified, ask a clarifying question and continue the conversation.

The app is organized around dataset context, schema panels, relationship panels, and a conversational query workspace for the user.

## Repository structure

```text
.
├── backend/                 # FastAPI app and Python data workflow
│   ├── api/                 # HTTP routes and response schemas
│   ├── database/            # PostgreSQL connectivity and query execution
│   ├── ingestion/           # File loading, multi-file ingestion, and schema detection
│   ├── llm/                 # LLM model abstraction
│   ├── rag/                 # Vector store and RAG retrieval helpers
│   ├── schema/              # Schema extraction and relationship support
│   ├── text_to_sql/         # Prompt building and SQL generation context
│   ├── validation/         # SQL validation and execution safety checks
│   └── workflow/            # Conversation session, graph and query state engine
├── frontend/                # Vite React frontend
├── data/                    # Project data and uploaded or processed artifacts
├── requirements.txt         # Python dependency list
├── .env.example             # Example environment configuration
├── docker-compose.yml       # Optional PostgreSQL local container
└── README.md                # Project documentation
```

## Backend architecture

The backend is organized around the following responsibilities:

- `backend/api/routes.py` serves the dataset upload route and conversation/query routes.
- `backend/database/connection.py` creates a PostgreSQL connection using environment variables.
- `backend/ingestion/` parses files and creates dataset metadata and schema structure.
- `backend/schema/` detects relationships and exposes schema metadata for the UI and query engine.
- `backend/workflow/` manages conversation state, query sessions, and the graph-based reasoning path.
- `backend/validation/` checks or normalizes generated SQL before execution.
- `backend/rag/` builds retrieval context for schema-aware prompting.

## Frontend architecture

The frontend is a Vite-based React UI. The main app file handles:

- upload of one or more dataset files
- state for query text, clarification state, schema, and dataset
- dataset panel and relationship panel visibility
- conversation reset and UI cleanup
- natural-language query flow and answer/result rendering

The UI is designed around a two-stage user experience:

1. A landing/upload action for the dataset.
2. A workspace with query, schema panel, result area, and clarification flow.

## Local setup

### 1. Clone the repository

```bash
git clone <repo-url>
cd rag-text-to-sql
```

### 2. Create and activate a Python environment

Use a virtual environment to keep Python dependencies separated from system packages:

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

### 4. Create the environment file

The project expects database and provider keys through environment variables. Copy the example file and adjust it:

```bash
copy .env.example .env
```

Then update the values in `.env`:

- `POSTGRES_HOST`
- `POSTGRES_PORT`
- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `GOOGLE_API_KEY`
- `GROQ_API_KEY`
- `HUGGINGFACE_API_KEY`

### 5. Start PostgreSQL

You can either:

- run your own PostgreSQL instance locally, or
- start the included Docker Compose setup:

```bash
docker compose up -d postgres
```

The Compose file creates a local `postgres:15` container with the default database name `rag_text_to_sql`.

### 6. Start the backend

From the workspace root:

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

The backend’s root page and health endpoints are available through the FastAPI app. The health route is:

```text
GET /api/health
```

### 7. Start the frontend

Install the frontend dependencies once and run Vite:

```bash
cd frontend
npm install
npm run dev
```

The frontend usually runs at:

```text
http://localhost:5173
```

## Environment configuration

The backend uses `python-dotenv` and expects environment variables to be loaded from `.env`. The most important values are:

```text
POSTGRES_HOST=localhost
POSTGRES_PORT=5432
POSTGRES_DB=rag_text_to_sql
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres
```

LLM providers are configured through optional keys for Google, Groq, and Hugging Face providers in the model abstraction layer.

## Data flow

The application is centered on the uploaded dataset and the schema graph that gets extracted from it.

1. `upload_dataset()` stores uploaded files in `data/uploads/`.
2. `load_multiple_files()` turns uploaded files into dataset resources and records.
3. `get_dataset_schema()` reads schema metadata and relationship data.
4. `start_query()` collects the question and begins the conversation.
5. `continue_query()` uses clarification and SQL follow-up prompts.
6. `execute_query()` runs generated SQL and returns answer rows.

## Testing

The current project has an ingestion smoke test in `backend/ingestion/test_ingestion.py`. A typical local validation command is:

```bash
python -m backend.ingestion.test_ingestion
```

For fuller automated coverage, the project should add backend API and query-flow tests using `pytest`.

## Example workflow

1. Open the frontend at the local Vite URL.
2. Click the upload panel and select one or more CSV or XLSX files.
3. Confirm that the schema is generated and the dataset panel opens.
4. Ask a question such as “Show the total revenue by department.”
5. If the query is ambiguous, answer the clarification question in the compact clarification input.
6. View the final answer and the generated result table.

## Features currently included

- Multi-file upload support
- Dataset schema and relationship panel
- Conversation query state
- Clarification follow-up UI
- SQL validation and query execution support
- RAG-style schema-aware retrieval and model integration

## Recommended next improvements

To move from a working prototype to a more robust project, consider:

- adding a production-ready database migration strategy
- generating a dependency lock file for Python
- adding a real regression test suite
- adding authentication and user ownership for datasets
- adding rate limiting and request logging
- migrating the app configuration to a centralized settings object

## Contribution notes

Keep generated folders such as `node_modules/`, `dist/`, and Python `__pycache__/` out of version control. The workspace already includes `.gitignore` for that purpose.
