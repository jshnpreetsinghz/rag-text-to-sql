from backend.database.connection import get_connection


def save_relationships(
    dataset_id: int,
    relationships: list[dict],
) -> int:
    if not relationships:
        return 0

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            for relationship in relationships:

                cursor.execute(
                    """
                    SELECT table_id
                    FROM system.dataset_tables
                    WHERE dataset_id = %s
                      AND table_name = %s
                    """,
                    (
                        dataset_id,
                        relationship["source_table"],
                    ),
                )

                source_table = cursor.fetchone()

                cursor.execute(
                    """
                    SELECT table_id
                    FROM system.dataset_tables
                    WHERE dataset_id = %s
                      AND table_name = %s
                    """,
                    (
                        dataset_id,
                        relationship["target_table"],
                    ),
                )

                target_table = cursor.fetchone()

                if not source_table or not target_table:
                    continue

                cursor.execute(
                    """
                    SELECT column_id
                    FROM system.dataset_columns
                    WHERE table_id = %s
                      AND column_name = %s
                    """,
                    (
                        source_table[0],
                        relationship["source_column"],
                    ),
                )

                source_column = cursor.fetchone()

                cursor.execute(
                    """
                    SELECT column_id
                    FROM system.dataset_columns
                    WHERE table_id = %s
                      AND column_name = %s
                    """,
                    (
                        target_table[0],
                        relationship["target_column"],
                    ),
                )

                target_column = cursor.fetchone()

                if not source_column or not target_column:
                    continue

                cursor.execute(
                    """
                    INSERT INTO system.dataset_relationships (
                        dataset_id,
                        source_table_id,
                        source_column_id,
                        target_table_id,
                        target_column_id,
                        relationship_type,
                        confidence
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (source_column_id, target_column_id)
                    DO UPDATE SET
                        confidence = EXCLUDED.confidence
                    """,
                    (
                        dataset_id,
                        source_table[0],
                        source_column[0],
                        target_table[0],
                        target_column[0],
                        relationship["relationship_type"],
                        relationship["confidence"],
                    ),
                )

        conn.commit()
        return len(relationships)

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()