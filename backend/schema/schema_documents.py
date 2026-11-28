from langchain_core.documents import Document

from backend.schema.schema_service import (
    get_dataset_schema,
    get_dataset_relationships,
)


def build_schema_documents(dataset_id: int) -> list[Document]:
    schema = get_dataset_schema(dataset_id)
    relationships = get_dataset_relationships(dataset_id)

    relationship_lines = []

    for relationship in relationships:
        relationship_lines.append(
            f"- {relationship['source_table']}.{relationship['source_column']} "
            f"→ {relationship['target_table']}.{relationship['target_column']} "
            f"(confidence: {relationship['confidence']})"
        )

    documents = []

    for table in schema["tables"]:
        lines = [
            f"Dataset: {schema['dataset_name']}",
            f"Table: {table['table_name']}",
            f"Rows: {table['row_count']}",
            "Columns:",
        ]

        for column in table["columns"]:
            samples = ", ".join(
                str(value)
                for value in (column["sample_values"] or [])
            )

            lines.append(
                f"- {column['column_name']} "
                f"(type: {column['data_type']}, "
                f"nullable: {column['nullable']}, "
                f"examples: {samples})"
            )

        if relationship_lines:
            lines.append("Relationships:")
            lines.extend(relationship_lines)

        documents.append(
            Document(
                page_content="\n".join(lines),
                metadata={
                    "dataset_id": dataset_id,
                    "dataset_name": schema["dataset_name"],
                    "table_name": table["table_name"],
                    "row_count": table["row_count"],
                },
            )
        )

    return documents