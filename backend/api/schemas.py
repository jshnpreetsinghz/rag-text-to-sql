from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel


class DatasetTableResponse(BaseModel):
    table: str
    rows: int
    columns: int
    source_name: str | None = None


class DatasetRelationshipResponse(BaseModel):
    source_table: str
    source_column: str
    target_table: str
    target_column: str
    relationship_type: str
    confidence: float | None = None


class DatasetUploadResponse(BaseModel):
    dataset_id: int
    dataset_name: str

    table_count: int
    tables: list[DatasetTableResponse]

    relationship_count: int
    relationships: list[
        DatasetRelationshipResponse
    ]

    conversation_id: str


class DatasetSummary(BaseModel):
    dataset_id: int
    dataset_name: str
    source_type: str
    source_name: str | None
    status: str
    created_at: datetime
    updated_at: datetime


class QueryRequest(BaseModel):
    conversation_id: str
    question: str


class QueryContinueRequest(BaseModel):
    conversation_id: str
    clarification_answer: str


class QueryResponse(BaseModel):
    status: Literal[
        "completed",
        "clarification_required",
    ]

    conversation_id: str

    clarification_question: str | None = None

    sql: str | None = None

    answer: str | None = None

    result: list[dict[str, Any]] | None = None