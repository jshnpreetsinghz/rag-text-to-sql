from typing import Any, TypedDict


class QueryState(TypedDict, total=False):
    # Dataset
    dataset_id: int

    # Conversation
    question: str
    conversation_history: list[dict[str, str]]

    # Query analysis
    query_intent: str
    needs_clarification: bool
    clarification_question: str

    # RAG
    retrieved_documents: list[Any]
    schema_context: str

    # LangChain prompt / LLM
    sql_prompt: Any
    generated_sql: str

    # Validation
    validation_error: str
    validated_sql: str

    # Database
    query_result: list[dict[str, Any]]

    # Final response
    final_answer: str

    # Error handling
    error: str

    clarification_attempts: int
    clarification_history: list[dict[str, str]]

    query_constraints: dict[str, Any]
    constraint_error: str
    retry_count: int