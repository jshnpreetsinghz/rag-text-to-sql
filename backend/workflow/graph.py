from langgraph.graph import StateGraph, START, END

from backend.workflow.state import QueryState

from backend.workflow.nodes import (
    analyze_question,
    detect_clarification,
    ask_clarification,
    retrieve_schema,
    extract_query_constraints,
    build_sql_request,
    validate_generated_sql,
    execute_validated_sql,
    generate_final_answer,
)


MAX_SQL_RETRIES = 2


def route_after_clarification_check(
    state: QueryState,
):
    if state.get("needs_clarification", False):
        return "ask_clarification"

    return "extract_query_constraints"


def route_after_sql_validation(
    state: QueryState,
):
    validation_error = state.get(
        "validation_error",
        "",
    )

    constraint_error = state.get(
        "constraint_error",
        "",
    )

    retry_count = state.get(
        "retry_count",
        0,
    )

    validated_sql = state.get(
        "validated_sql",
        "",
    )

    # SQL passed all validation checks.
    if (
        not validation_error
        and not constraint_error
        and validated_sql
    ):
        return "execute"

    # SQL failed validation and retries remain.
    if (
        validation_error or constraint_error
    ) and retry_count < MAX_SQL_RETRIES:
        return "retry_sql"

    # Retries exhausted.
    return "failed"


def sql_generation_failed(
    state: QueryState,
):
    error = (
        state.get("validation_error")
        or state.get("constraint_error")
        or "SQL generation failed."
    )

    return {
        **state,
        "final_answer": (
            "I couldn't generate a valid SQL query "
            "after multiple attempts.\n\n"
            f"Reason: {error}"
        ),
    }


def build_query_graph(
    checkpointer=None,
):
    graph = StateGraph(QueryState)

    # --------------------------------------------------
    # Nodes
    # --------------------------------------------------

    graph.add_node(
        "analyze_question",
        analyze_question,
    )

    graph.add_node(
        "detect_clarification",
        detect_clarification,
    )

    graph.add_node(
        "ask_clarification",
        ask_clarification,
    )

    graph.add_node(
        "extract_query_constraints",
        extract_query_constraints,
    )

    graph.add_node(
        "retrieve_schema",
        retrieve_schema,
    )

    graph.add_node(
        "build_sql_request",
        build_sql_request,
    )

    graph.add_node(
        "validate_generated_sql",
        validate_generated_sql,
    )

    graph.add_node(
        "execute_validated_sql",
        execute_validated_sql,
    )

    graph.add_node(
        "generate_final_answer",
        generate_final_answer,
    )

    graph.add_node(
        "sql_generation_failed",
        sql_generation_failed,
    )

    # --------------------------------------------------
    # Main workflow
    # --------------------------------------------------

    graph.add_edge(
        START,
        "analyze_question",
    )

    graph.add_edge(
        "analyze_question",
        "detect_clarification",
    )

    # --------------------------------------------------
    # Clarification routing
    # --------------------------------------------------

    graph.add_conditional_edges(
        "detect_clarification",
        route_after_clarification_check,
        {
            "ask_clarification": "ask_clarification",
            "extract_query_constraints": (
                "extract_query_constraints"
            ),
        },
    )

    graph.add_edge(
        "ask_clarification",
        END,
    )

    # --------------------------------------------------
    # SQL generation pipeline
    # --------------------------------------------------

    graph.add_edge(
        "extract_query_constraints",
        "retrieve_schema",
    )

    graph.add_edge(
        "retrieve_schema",
        "build_sql_request",
    )

    graph.add_edge(
        "build_sql_request",
        "validate_generated_sql",
    )

    # --------------------------------------------------
    # Validation + retry routing
    # --------------------------------------------------

    graph.add_conditional_edges(
        "validate_generated_sql",
        route_after_sql_validation,
        {
            "retry_sql": "build_sql_request",
            "execute": "execute_validated_sql",
            "failed": "sql_generation_failed",
        },
    )

    # --------------------------------------------------
    # Execution
    # --------------------------------------------------

    graph.add_edge(
        "execute_validated_sql",
        "generate_final_answer",
    )

    # --------------------------------------------------
    # Final answer
    # --------------------------------------------------

    graph.add_edge(
        "generate_final_answer",
        END,
    )

    # --------------------------------------------------
    # Failed SQL generation
    # --------------------------------------------------

    graph.add_edge(
        "sql_generation_failed",
        END,
    )

    return graph.compile(
        checkpointer=checkpointer,
    )