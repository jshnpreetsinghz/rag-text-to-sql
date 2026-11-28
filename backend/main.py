from fastapi import FastAPI

from backend.database.connection import get_connection
from backend.api.routes import router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI(
    title="RAG-Based Conversational Text-to-SQL",
    description=(
        "Backend API for conversational Text-to-SQL "
        "with RAG and intelligent query clarification."
    ),
    version="0.1.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    router,
    prefix="/api",
)


@app.get("/")
def root():
    return {
        "message": (
            "RAG-Based Conversational Text-to-SQL "
            "API is running"
        )
    }


@app.get("/api/health")
def health_check():
    try:
        conn = get_connection()

        with conn.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()

        conn.close()

        return {
            "status": "healthy",
            "database": "connected",
            "test": result[0],
        }

    except Exception as exc:
        return {
            "status": "unhealthy",
            "database": "disconnected",
            "error": str(exc),
        }
