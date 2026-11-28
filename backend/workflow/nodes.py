from langchain_core.prompts import ChatPromptTemplate

from backend.rag.indexer import DatasetRAG
from backend.text_to_sql.prompt_builder import (
    build_sql_prompt,
    build_answer_prompt,
)
from backend.llm.model import invoke_llm
from backend.validation.sql_validator import (
    validate_sql,
    validate_query_constraints,
)
from backend.schema.schema_service import get_dataset_schema
from backend.database.executor import execute_query
from backend.schema.schema_service import get_dataset_relationships
from backend.text_to_sql.prompt_builder import build_sql_prompt
from backend.workflow.state import QueryState



def _extract_text(content):
    if isinstance(content, str):
        return content

    if isinstance(content, list):
        text_parts = []

        for item in content:
            if isinstance(item, dict):
                text_parts.append(
                    _extract_text(
                        item.get("text", item.get("content", ""))
                    )
                )
            elif isinstance(item, str):
                text_parts.append(item)

        return "".join(text_parts)

    if isinstance(content, dict):
        if "text" in content:
            return str(content["text"])

        if "content" in content:
            return _extract_text(content["content"])

        return "".join(
            str(value)
            for value in content.values()
            if isinstance(value, (str, int, float, bool))
        )

    if content is None:
        return ""

    return str(content)


def _clean_sql(sql_text):
    sql_text = sql_text.strip()

    # Remove Markdown code fences if the LLM returns them.
    if sql_text.startswith("```"):
        lines = sql_text.splitlines()

        # Remove opening ``` or ```sql
        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]

        # Remove closing ```
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        sql_text = "\n".join(lines).strip()

    # Remove a remaining "sql" prefix if present.
    if sql_text.lower().startswith("sql\n"):
        sql_text = sql_text[4:].strip()

    return sql_text
def analyze_question(state):
    question = state["question"].strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    return {
        "question": question,
        "query_intent": "sql_query",
        "needs_clarification": False,
        "clarification_question": "",
    }


def retrieve_schema(state):
    dataset_id = state["dataset_id"]
    question = state["question"]

    rag = DatasetRAG()

    # Build/rebuild the dataset-specific vector index.
    rag.index_dataset(dataset_id)

    documents = rag.search(
        dataset_id,
        question,
        3,
    )

    if not documents:
        raise ValueError(
            "No relevant schema information found."
        )

    schema_context = "\n\n".join(
        document.page_content
        for document in documents
    )

    return {
        "retrieved_documents": documents,
        "schema_context": schema_context,
    }


def build_sql_request(state):
    dataset_id = state["dataset_id"]
    question = state["question"]

    schema_context = state.get(
        "schema_context",
        "",
    )

    query_constraints = state.get(
        "query_constraints",
        {},
    )

    retry_count = state.get(
        "retry_count",
        0,
    )

    validation_error = state.get(
        "validation_error",
        "",
    )

    constraint_error = state.get(
        "constraint_error",
        "",
    )

    relationships = get_dataset_relationships(
        dataset_id
    )

    relationship_context = "\n".join(
        f"{relationship['source_table']}."
        f"{relationship['source_column']} "
        f"→ "
        f"{relationship['target_table']}."
        f"{relationship['target_column']} "
        f"(confidence: "
        f"{relationship['confidence']})"
        for relationship in relationships
    )

    prompt_question = question

    if validation_error or constraint_error:
        error = (
            validation_error
            or constraint_error
        )

        prompt_question = (
            f"{question}\n\n"
            "IMPORTANT: The previous SQL generation "
            "failed validation.\n"
            f"Validation feedback: {error}\n\n"
            "Generate a corrected SQL query that "
            "strictly follows the user's original "
            "request and all constraints."
        )

        retry_count += 1

    prompt = build_sql_prompt(
        question=prompt_question,
        schema_context=schema_context,
        query_constraints=query_constraints,
        relationship_context=relationship_context,
    )

    response = invoke_llm(prompt)

    generated_sql = _clean_sql(response.content)

    return {
        **state,
        "sql_prompt": prompt.to_string(),
        "generated_sql": generated_sql,
        "relationship_context": relationship_context,
        "retry_count": retry_count,
        "validation_error": "",
        "constraint_error": "",
    }
def validate_generated_sql(state):
    dataset_id = state["dataset_id"]
    generated_sql = state["generated_sql"]

    schema = get_dataset_schema(dataset_id)

    allowed_tables = [
        table["table_name"]
        for table in schema["tables"]
    ]

    try:
        validated_sql = validate_sql(
            generated_sql,
            allowed_tables,
        )
    except ValueError as exc:
        return {
            "validated_sql": "",
            "validation_error": str(exc),
            "constraint_error": "",
        }

    try:
        validate_query_constraints(
            validated_sql,
            state.get("query_constraints", {}),
        )
    except ValueError as exc:
        return {
            "validated_sql": "",
            "validation_error": "",
            "constraint_error": str(exc),
        }

    return {
        "validated_sql": validated_sql,
        "validation_error": "",
        "constraint_error": "",
    }
def execute_validated_sql(state):
    validated_sql = state["validated_sql"]

    query_result = execute_query(validated_sql)

    return {
        "query_result": query_result,
    }


def generate_final_answer(state):
    question = state["question"]
    query_result = state.get("query_result", [])

    prompt = build_answer_prompt(
        question=question,
        query_result=query_result,
    )

    prompt_text = prompt.to_string()

    response = invoke_llm(prompt_text)

    answer = _extract_text(
        response.content
    ).strip()

    if not answer:
        raise ValueError(
            "LLM returned an empty final answer."
        )

    return {
        "final_answer": answer,
    }

def _is_obviously_clear_query(question: str) -> bool:
    normalized = " ".join(question.lower().split())

    clear_patterns = [
        "show all ",
        "list all ",
        "display all ",
        "get all ",
        "give me all ",
        "show every ",
        "list every ",
        "display every ",
    ]

    return any(
        normalized.startswith(pattern)
        for pattern in clear_patterns
    )
def detect_clarification(state: QueryState):
    question = state.get("question", "").strip()
    schema_context = state.get("schema_context", "")

    history = state.get("conversation_history", [])

    history_text = "\n".join(
        str(item)
        for item in history
    )

    prompt = f"""
You are the clarification decision component of a conversational Text-to-SQL system.

Your job is NOT to ask questions unnecessarily.

Determine whether the user's request contains a REAL ambiguity that could
produce materially different SQL queries or materially different results.

USER QUESTION:
{question}

SCHEMA:
{schema_context}

CONVERSATION HISTORY:
{history_text}

Follow these rules strictly:

1. If the question is clear enough to answer with SQL, DO NOT ask for clarification.

2. "Show all students", "list all students", "display all students", etc.
   are already clear. Do NOT ask what columns to show.
   SELECT * is acceptable.

3. If the user explicitly says "all", preserve that meaning.

4. Do NOT ask about:
   - output formatting
   - column preferences
   - table names when the target table is obvious
   - unnecessary filters
   - whether SELECT * is acceptable
   - information that can safely be inferred from the schema

5. Ask for clarification when two or more reasonable interpretations would
   produce materially different SQL/results.

6. Typical examples requiring clarification:
   - "top students" when the ranking metric is unspecified
   - "best students" when "best" could mean average, total, highest mark, etc.
   - "sales" when multiple sales-related tables represent different concepts

7. Ask ONLY ONE clarification question at a time.

8. Prefer concrete choices:
   "Do you mean average marks, total marks, or highest individual mark?"

9. Do NOT combine several unrelated questions into one response.

10. If a reasonable default can be safely inferred, use the default instead
    of asking the user.

Return EXACTLY this format:

NEEDS_CLARIFICATION: YES
QUESTION: <one focused clarification question>

OR

NEEDS_CLARIFICATION: NO
QUESTION:
"""

    response = invoke_llm(prompt)

    text = response.content if hasattr(response, "content") else str(response)
    text = text.strip()

    needs_clarification = False
    clarification_question = ""

    for line in text.splitlines():
        line = line.strip()

        if line.upper().startswith("NEEDS_CLARIFICATION:"):
            value = line.split(":", 1)[1].strip().upper()
            needs_clarification = value == "YES"

        elif line.upper().startswith("QUESTION:"):
            clarification_question = line.split(":", 1)[1].strip()

    if not needs_clarification:
        clarification_question = ""

    return {
        **state,
        "needs_clarification": needs_clarification,
        "clarification_question": clarification_question,
    }


def ask_clarification(state):
    return {
        "clarification_question": state.get(
            "clarification_question",
            "Could you clarify your question?",
        )
    }


def resolve_clarification(state):
    """
    Combine the original question with the user's
    clarification so downstream Text-to-SQL receives
    a complete question.
    """

    original_question = state["question"]

    history = state.get(
        "conversation_history",
        [],
    )

    if not history:
        return {
            "question": original_question,
        }

    clarification_answer = history[-1].get(
        "content",
        "",
    ).strip()

    if not clarification_answer:
        return {
            "question": original_question,
        }

    resolved_question = (
        f"Original question: {original_question}\n"
        f"User clarification: {clarification_answer}"
    )

    return {
        "question": resolved_question,
        "needs_clarification": False,
        "clarification_question": "",
    }
def extract_query_constraints(state):
    """
    Extract explicit constraints from the user's resolved question.

    The result is intentionally small and structured so that
    downstream SQL generation and validation can enforce it.
    """

    question = state["question"]

    constraint_prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
You extract explicit SQL-relevant constraints from a user's
natural-language question.

Return exactly these three lines:

METRIC: <column name or EMPTY>
RANKING: <asc, desc, or EMPTY>
LIMIT: <integer or EMPTY>

Rules:

- Extract a metric only when the user explicitly identifies one.
- "highest marks", "top by marks", and "top students by marks"
  imply metric = marks and ranking = desc.
- "lowest marks" implies ranking = asc.
- "top 2", "first 5", "best 10" imply the corresponding LIMIT.
- Do not invent a column.
- If something is not explicitly specified, return EMPTY.
- Return only the three required lines.

User question:
{question}
""",
            ),
        ]
    )

    prompt = constraint_prompt.invoke(
        {"question": question}
    )

    response = invoke_llm(prompt)

    response_text = _extract_text(
        response.content
    ).strip()

    constraints = {}

    for line in response_text.splitlines():
        line = line.strip()

        if line.upper().startswith("METRIC:"):
            value = line.split(":", 1)[1].strip()

            if value and value.upper() != "EMPTY":
                constraints["metric"] = value

        elif line.upper().startswith("RANKING:"):
            value = line.split(":", 1)[1].strip().lower()

            if value in {"asc", "desc"}:
                constraints["ranking"] = value

        elif line.upper().startswith("LIMIT:"):
            value = line.split(":", 1)[1].strip()

            if value.isdigit():
                constraints["limit"] = int(value)

    return {
        "query_constraints": constraints,
        "constraint_error": "",
    }