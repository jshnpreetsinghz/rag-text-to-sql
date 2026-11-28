from uuid import uuid4

from backend.database.connection import get_connection


def create_conversation(dataset_id: int) -> str:
    conversation_id = str(uuid4())

    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO system.conversations (conversation_id, dataset_id)
                VALUES (%s, %s)
                """,
                (conversation_id, dataset_id),
            )
        conn.commit()
        return conversation_id
    finally:
        conn.close()


def get_dataset_id(conversation_id: str) -> int:
    conn = get_connection()
    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT dataset_id
                FROM system.conversations
                WHERE conversation_id = %s
                """,
                (conversation_id,),
            )
            row = cursor.fetchone()

            if not row:
                raise ValueError(
                    f"Conversation {conversation_id} does not exist."
                )

            return row[0]
    finally:
        conn.close()