import os

from langgraph.checkpoint.sqlite import SqliteSaver

from backend.workflow.graph import build_query_graph


CHECKPOINT_DB = os.path.join(
    "data",
    "conversation_checkpoints.sqlite",
)


def get_checkpointer():
    os.makedirs("data", exist_ok=True)
    return SqliteSaver.from_conn_string(CHECKPOINT_DB)


def start_query(
    dataset_id: int,
    question: str,
    conversation_id: str,
):
    with get_checkpointer() as checkpointer:
        graph = build_query_graph(checkpointer)

        config = {
            "configurable": {
                "thread_id": conversation_id
            }
        }

        state = {
            "dataset_id": dataset_id,
            "question": question,
            "conversation_history": [
                {
                    "role": "user",
                    "content": question,
                }
            ],
            "clarification_attempts": 0,
            "clarification_history": [],
        }

        return graph.invoke(
            state,
            config=config,
        )


def continue_query(
    dataset_id: int,
    conversation_id: str,
    clarification_answer: str,
):
    with get_checkpointer() as checkpointer:
        graph = build_query_graph(checkpointer)

        config = {
            "configurable": {
                "thread_id": conversation_id
            }
        }

        previous_state = graph.get_state(config)

        if not previous_state.values:
            raise ValueError(
                f"Conversation '{conversation_id}' was not found."
            )

        state = previous_state.values

        original_question = state["question"]

        history = list(
            state.get(
                "conversation_history",
                [],
            )
        )

        clarification_question = state.get(
            "clarification_question",
            "",
        )

        history.extend(
            [
                {
                    "role": "assistant",
                    "content": clarification_question,
                },
                {
                    "role": "user",
                    "content": clarification_answer,
                },
            ]
        )

        clarification_history = list(
            state.get(
                "clarification_history",
                [],
            )
        )

        clarification_history.append(
            {
                "question": clarification_question,
                "answer": clarification_answer,
            }
        )

        resolved_question = (
            f"Original question: {original_question}\n"
            f"User clarification: {clarification_answer}"
        )

        updated_state = {
            "dataset_id": dataset_id,
            "question": resolved_question,
            "conversation_history": history,
            "clarification_history": clarification_history,
            "clarification_attempts": (
                state.get(
                    "clarification_attempts",
                    0,
                ) + 1
            ),
            "needs_clarification": False,
            "clarification_question": "",
            "query_constraints": {},
            "constraint_error": "",
            "retry_count": 0,
        }

        return graph.invoke(
            updated_state,
            config=config,
        )