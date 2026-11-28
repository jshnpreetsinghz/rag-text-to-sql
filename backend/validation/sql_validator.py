import re

import sqlglot
from sqlglot import exp


def validate_sql(sql_query: str, allowed_tables: list[str]) -> str:
    if not sql_query or not sql_query.strip():
        raise ValueError("SQL query is empty.")

    sql_query = sql_query.strip()

    try:
        statements = sqlglot.parse(sql_query, read="postgres")
    except Exception as exc:
        raise ValueError(f"Invalid SQL syntax: {exc}") from exc

    if len(statements) != 1:
        raise ValueError("Only one SQL statement is allowed.")

    statement = statements[0]

    if not isinstance(statement, exp.Select):
        raise ValueError("Only SELECT queries are allowed.")

    referenced_tables = set()

    for table in statement.find_all(exp.Table):
        if table.db:
            table_name = f"{table.db}.{table.name}"
        else:
            table_name = table.name

        referenced_tables.add(table_name.lower())

    allowed = {table.lower() for table in allowed_tables}

    unauthorized = referenced_tables - allowed

    if unauthorized:
        raise ValueError(
            "Query references unauthorized table(s): "
            f"{', '.join(sorted(unauthorized))}"
        )

    return statement.sql(dialect="postgres")


def validate_query_constraints(
    sql_query: str,
    constraints: dict,
) -> None:
    """
    Verify that generated SQL respects explicit
    constraints extracted from the user's request.

    This is intentionally separate from general SQL
    safety validation.
    """

    if not constraints:
        return

    sql_lower = sql_query.lower()

    requested_limit = constraints.get("limit")

    if requested_limit is not None:
        limit_match = re.search(
            r"\blimit\s+(\d+)",
            sql_lower,
        )

        if not limit_match:
            raise ValueError(
                f"Required LIMIT {requested_limit} "
                "is missing from the generated SQL."
            )

        actual_limit = int(limit_match.group(1))

        if actual_limit != int(requested_limit):
            raise ValueError(
                f"Requested LIMIT {requested_limit}, "
                f"but generated SQL uses LIMIT {actual_limit}."
            )

    metric = constraints.get("metric")

    if metric:
        metric_lower = str(metric).lower()

        if metric_lower not in sql_lower:
            raise ValueError(
                f"Required metric '{metric}' "
                "was not found in the generated SQL."
            )

    ranking = constraints.get("ranking")

    if ranking and metric:
        order_pattern = re.compile(
            rf"\border\s+by\s+.*\b{re.escape(str(metric).lower())}\b"
            rf".*\b{'desc' if ranking == 'desc' else 'asc'}\b",
            re.IGNORECASE | re.DOTALL,
        )

        if not order_pattern.search(sql_query):
            raise ValueError(
                f"Expected {metric} to be ordered "
                f"{ranking.upper()}."
            )