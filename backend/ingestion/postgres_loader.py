import json
import re
from pathlib import Path

from psycopg import sql

from backend.database.connection import get_connection


def normalize_column_name(name: str) -> str:
    name = str(name).strip().lower()
    name = re.sub(r"[^a-z0-9_]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")

    if not name:
        name = "column"

    if name[0].isdigit():
        name = f"column_{name}"

    return name


def get_postgres_type(dtype) -> str:
    dtype = str(dtype)

    if "int" in dtype:
        return "BIGINT"

    if "float" in dtype:
        return "DOUBLE PRECISION"

    if "bool" in dtype:
        return "BOOLEAN"

    if "datetime" in dtype:
        return "TIMESTAMP"

    return "TEXT"


def _safe_table_name(file_name: str) -> str:
    name = Path(file_name).stem.lower()

    name = re.sub(r"[^a-z0-9_]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")

    if not name:
        raise ValueError("Could not derive a valid table name.")

    return name[:200]


def create_dataset(
    dataset_name: str,
    source_type: str = "MULTI_FILE",
    source_name: str | None = None,
) -> int:
    conn = get_connection()

    try:
        with conn.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO system.datasets
                    (dataset_name, source_type, source_name)
                VALUES (%s, %s, %s)
                RETURNING dataset_id
                """,
                (
                    dataset_name,
                    source_type,
                    source_name or dataset_name,
                ),
            )

            dataset_id = cursor.fetchone()[0]

        conn.commit()
        return dataset_id

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def load_to_existing_dataset(
    dataframe,
    dataset_id: int,
    source_type: str = "CSV",
    source_name: str | None = None,
):
    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            cursor.execute(
                """
                SELECT dataset_name
                FROM system.datasets
                WHERE dataset_id = %s
                """,
                (dataset_id,),
            )

            dataset_row = cursor.fetchone()

            if not dataset_row:
                raise ValueError(
                    f"Dataset {dataset_id} does not exist."
                )

            schema_name = f"dataset_{dataset_id}"

            cursor.execute(
                sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(
                    sql.Identifier(schema_name)
                )
            )

            table_name = _safe_table_name(
                source_name or "table"
            )

            columns = []
            normalized_names = []

            for column in dataframe.columns:
                normalized = normalize_column_name(column)
                normalized_names.append(normalized)

                columns.append(
                    sql.SQL("{} {}").format(
                        sql.Identifier(normalized),
                        sql.SQL(
                            get_postgres_type(
                                dataframe[column].dtype
                            )
                        ),
                    )
                )

            cursor.execute(
                sql.SQL(
                    "CREATE TABLE {}.{} ({})"
                ).format(
                    sql.Identifier(schema_name),
                    sql.Identifier(table_name),
                    sql.SQL(", ").join(columns),
                )
            )

            for row in dataframe.itertuples(
                index=False,
                name=None,
            ):
                cursor.execute(
                    sql.SQL(
                        "INSERT INTO {}.{} ({}) VALUES ({})"
                    ).format(
                        sql.Identifier(schema_name),
                        sql.Identifier(table_name),
                        sql.SQL(", ").join(
                            map(
                                sql.Identifier,
                                normalized_names,
                            )
                        ),
                        sql.SQL(", ").join(
                            sql.Placeholder()
                            for _ in normalized_names
                        ),
                    ),
                    row,
                )

            full_table_name = f"{schema_name}.{table_name}"

            cursor.execute(
                """
                INSERT INTO system.dataset_tables
                    (dataset_id, table_name, row_count)
                VALUES (%s, %s, %s)
                RETURNING table_id
                """,
                (
                    dataset_id,
                    full_table_name,
                    len(dataframe),
                ),
            )

            table_id = cursor.fetchone()[0]

            for position, column in enumerate(
                dataframe.columns,
                start=1,
            ):
                cursor.execute(
                    """
                    INSERT INTO system.dataset_columns
                        (
                            table_id,
                            column_name,
                            data_type,
                            ordinal_position,
                            nullable,
                            sample_values
                        )
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        table_id,
                        normalized_names[position - 1],
                        get_postgres_type(
                            dataframe[column].dtype
                        ),
                        position,
                        bool(
                            dataframe[column].isna().any()
                        ),
                        json.dumps(
                            dataframe[column]
                            .dropna()
                            .astype(str)
                            .drop_duplicates()
                            .head(5)
                            .tolist()
                        ),
                    ),
                )

        conn.commit()

        return {
            "dataset_id": dataset_id,
            "table": full_table_name,
            "rows": len(dataframe),
            "columns": len(dataframe.columns),
            "source_name": source_name,
        }

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


def load_to_postgres(
    dataframe,
    dataset_name: str,
    source_type: str = "CSV",
    source_name: str | None = None,
):
    dataset_id = create_dataset(
        dataset_name=dataset_name,
        source_type=source_type,
        source_name=source_name,
    )

    return load_to_existing_dataset(
        dataframe=dataframe,
        dataset_id=dataset_id,
        source_type=source_type,
        source_name=source_name or dataset_name,
    )