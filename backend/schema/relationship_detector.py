import re


def _short_table_name(table_name: str) -> str:
    return table_name.split(".")[-1].lower()


def detect_relationships(schema: dict) -> list[dict]:
    tables = schema.get("tables", [])
    relationships = []

    for source_table in tables:
        source_full_name = source_table["table_name"]
        source_name = _short_table_name(source_full_name)

        for source_column in source_table.get("columns", []):
            source_col = source_column["column_name"].lower()

            for target_table in tables:
                target_full_name = target_table["table_name"]
                target_name = _short_table_name(target_full_name)

                if source_full_name == target_full_name:
                    continue

                for target_column in target_table.get("columns", []):
                    target_col = target_column["column_name"].lower()

                    confidence = 0.0

                    if (
                        source_col == target_col
                        and source_col.endswith("_id")
                    ):
                        confidence = 0.95

                    elif (
                        source_col == f"{target_name.rstrip('s')}_id"
                        and target_col == source_col
                    ):
                        confidence = 0.90

                    if confidence > 0:
                        relationships.append(
                            {
                                "source_table": source_full_name,
                                "source_column": source_column["column_name"],
                                "target_table": target_full_name,
                                "target_column": target_column["column_name"],
                                "relationship_type": "INFERRED",
                                "confidence": confidence,
                            }
                        )

    return _deduplicate_relationships(relationships)


def _deduplicate_relationships(
    relationships: list[dict],
) -> list[dict]:

    seen = set()
    result = []

    for relationship in relationships:
        key = (
            relationship["source_table"],
            relationship["source_column"],
            relationship["target_table"],
            relationship["target_column"],
        )

        if key in seen:
            continue

        seen.add(key)
        result.append(relationship)

    return result