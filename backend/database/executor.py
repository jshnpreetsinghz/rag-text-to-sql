from backend.database.connection import get_connection


def execute_query(sql_query: str) -> list[dict]:
    """
    Execute a validated read-only SQL query and return rows as dictionaries.
    """

    if not sql_query or not sql_query.strip():
        raise ValueError("SQL query is empty.")

    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(sql_query)

            columns = [description.name for description in cursor.description]
            rows = cursor.fetchall()

            return [
                dict(zip(columns, row))
                for row in rows
            ]

    finally:
        conn.close()