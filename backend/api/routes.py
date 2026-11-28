from pathlib import Path
from shutil import copyfileobj
from uuid import uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.encoders import jsonable_encoder

from backend.api.schemas import (
    DatasetSummary,
    DatasetUploadResponse,
    QueryContinueRequest,
    QueryRequest,
    QueryResponse,
)
from backend.database.connection import get_connection
from backend.ingestion.multi_file_loader import load_multiple_files
from backend.schema.schema_service import get_dataset_schema
from backend.workflow.conversation import (
    continue_query,
    start_query,
)
from backend.workflow.session import (
    create_conversation,
    get_dataset_id,
)


router = APIRouter()

UPLOAD_DIR = Path("data/uploads")

ALLOWED_EXTENSIONS = {
    ".csv",
    ".xlsx",
}


@router.post("/datasets/upload", response_model=DatasetUploadResponse)
async def upload_dataset(
    files: list[UploadFile] = File(...),
):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="At least one dataset file is required.",
        )

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    stored_paths = []

    try:
        for file in files:
            filename = Path(file.filename or "").name

            if not filename:
                raise HTTPException(
                    status_code=400,
                    detail="Filename is required.",
                )

            extension = Path(filename).suffix.lower()

            if extension not in ALLOWED_EXTENSIONS:
                raise HTTPException(
                    status_code=400,
                    detail="Only CSV and XLSX files are supported.",
                )

            stored_filename = f"{uuid4().hex}_{filename}"
            stored_path = UPLOAD_DIR / stored_filename

            with stored_path.open("wb") as destination:
                copyfileobj(file.file, destination)

            stored_paths.append(stored_path)

        first_filename = Path(
            files[0].filename or "dataset"
        ).name

        dataset_name = Path(first_filename).stem

        result = load_multiple_files(
            file_paths=[
                str(path)
                for path in stored_paths
            ],
            dataset_name=dataset_name,
        )

        conversation_id = create_conversation(
            result["dataset_id"]
        )

        return {
            "dataset_id": result["dataset_id"],
            "dataset_name": result["dataset_name"],
            "table_count": result["table_count"],
            "tables": result["tables"],
            "relationship_count": result["relationship_count"],
            "relationships": result["relationships"],
            "conversation_id": conversation_id,
        }

    except HTTPException:
        raise

    except Exception as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    finally:
        for stored_path in stored_paths:
            if stored_path.exists():
                stored_path.unlink()

@router.get(
    "/datasets",
    response_model=list[DatasetSummary],
)
def list_datasets():
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    dataset_id,
                    dataset_name,
                    source_type,
                    source_name,
                    status,
                    created_at,
                    updated_at
                FROM system.datasets
                ORDER BY created_at DESC
                """
            )

            rows = cursor.fetchall()

            return [
                {
                    "dataset_id": row[0],
                    "dataset_name": row[1],
                    "source_type": row[2],
                    "source_name": row[3],
                    "status": row[4],
                    "created_at": row[5],
                    "updated_at": row[6],
                }
                for row in rows
            ]

    finally:
        conn.close()


@router.get(
    "/datasets/{dataset_id}/schema",
)
def dataset_schema(
    dataset_id: int,
):
    try:
        return get_dataset_schema(
            dataset_id
        )

    except ValueError as exc:
        raise HTTPException(
            status_code=404,
            detail=str(exc),
        ) from exc


@router.post(
    "/query",
    response_model=QueryResponse,
)
def query(
    request: QueryRequest,
):
    try:
        dataset_id = get_dataset_id(
            request.conversation_id
        )

        state = start_query(
            dataset_id=dataset_id,
            question=request.question,
            conversation_id=(
                request.conversation_id
            ),
        )

        if state.get(
            "needs_clarification"
        ):
            return {
                "status": (
                    "clarification_required"
                ),
                "conversation_id": (
                    request.conversation_id
                ),
                "clarification_question": (
                    state.get(
                        "clarification_question"
                    )
                ),
            }

        return {
            "status": "completed",
            "conversation_id": (
                request.conversation_id
            ),
            "sql": state.get(
                "validated_sql"
            ),
            "answer": state.get(
                "final_answer"
            ),
            "result": jsonable_encoder(
                state.get(
                    "query_result",
                    [],
                )
            ),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc


@router.post(
    "/query/continue",
    response_model=QueryResponse,
)
def continue_query_endpoint(
    request: QueryContinueRequest,
):
    try:
        dataset_id = get_dataset_id(
            request.conversation_id
        )

        state = continue_query(
            dataset_id=dataset_id,
            conversation_id=(
                request.conversation_id
            ),
            clarification_answer=(
                request.clarification_answer
            ),
        )

        if state.get(
            "needs_clarification"
        ):
            return {
                "status": (
                    "clarification_required"
                ),
                "conversation_id": (
                    request.conversation_id
                ),
                "clarification_question": (
                    state.get(
                        "clarification_question"
                    )
                ),
            }

        return {
            "status": "completed",
            "conversation_id": (
                request.conversation_id
            ),
            "sql": state.get(
                "validated_sql"
            ),
            "answer": state.get(
                "final_answer"
            ),
            "result": jsonable_encoder(
                state.get(
                    "query_result",
                    [],
                )
            ),
        }

    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=str(exc),
        ) from exc