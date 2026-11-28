from backend.database.connection import get_connection


def get_dataset_schema(dataset_id: int) -> dict:
    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    d.dataset_name,
                    t.table_name,
                    t.row_count
                FROM system.datasets d
                JOIN system.dataset_tables t
                    ON d.dataset_id = t.dataset_id
                WHERE d.dataset_id = %s
                ORDER BY t.table_name
                """,
                (dataset_id,),
            )

            table_rows = cursor.fetchall()

            if not table_rows:
                raise ValueError(
                    f"Dataset {dataset_id} not found."
                )

            tables = []

            for dataset_name, table_name, row_count in table_rows:

                cursor.execute(
                    """
                    SELECT
                        column_name,
                        data_type,
                        nullable,
                        description,
                        sample_values
                    FROM system.dataset_columns
                    WHERE table_id = (
                        SELECT table_id
                        FROM system.dataset_tables
                        WHERE dataset_id = %s
                          AND table_name = %s
                    )
                    ORDER BY ordinal_position
                    """,
                    (dataset_id, table_name),
                )

                columns = []

                for row in cursor.fetchall():
                    columns.append(
                        {
                            "column_name": row[0],
                            "data_type": row[1],
                            "nullable": row[2],
                            "description": row[3],
                            "sample_values": row[4],
                        }
                    )

                tables.append(
                    {
                        "table_name": table_name,
                        "row_count": row_count,
                        "columns": columns,
                    }
                )

            return {
                "dataset_id": dataset_id,
                "dataset_name": table_rows[0][0],
                "tables": tables,
            }

    finally:
        conn.close()
def get_dataset_relationships(dataset_id: int) -> list[dict]:
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                SELECT
                    st.table_name,
                    sc.column_name,
                    tt.table_name,
                    tc.column_name,
                    r.relationship_type,
                    r.confidence
                FROM system.dataset_relationships r
                JOIN system.dataset_tables st
                    ON r.source_table_id = st.table_id
                JOIN system.dataset_columns sc
                    ON r.source_column_id = sc.column_id
                JOIN system.dataset_tables tt
                    ON r.target_table_id = tt.table_id
                JOIN system.dataset_columns tc
                    ON r.target_column_id = tc.column_id
                WHERE r.dataset_id = %s
                ORDER BY st.table_name, sc.column_name
                """,
                (dataset_id,),
            )

            return [
                {
                    "source_table": row[0],
                    "source_column": row[1],
                    "target_table": row[2],
                    "target_column": row[3],
                    "relationship_type": row[4],
                    "confidence": (
                        float(row[5])
                        if row[5] is not None
                        else None
                    ),
                }
                for row in cursor.fetchall()
            ]

    finally:
        conn.close()