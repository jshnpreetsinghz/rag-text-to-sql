from pathlib import Path

from backend.ingestion.file_loader import load_dataset
from backend.ingestion.postgres_loader import (
    create_dataset,
    load_to_existing_dataset,
)
from backend.schema.relationship_detector import detect_relationships
from backend.schema.schema_service import get_dataset_schema
from backend.schema.relationship_service import save_relationships


def load_multiple_files(
    file_paths: list[str],
    dataset_name: str,
) -> dict:

    if not file_paths:
        raise ValueError("At least one dataset file is required.")

    dataset_id = create_dataset(
        dataset_name=dataset_name,
        source_type="MULTI_FILE",
        source_name=", ".join(
            Path(path).name for path in file_paths
        ),
    )

    tables = []

    try:
        for file_path in file_paths:
            path = Path(file_path)

            dataframe = load_dataset(str(path))

            result = load_to_existing_dataset(
                dataframe=dataframe,
                dataset_id=dataset_id,
                source_type=path.suffix.replace(".", "").upper(),
                source_name=path.name,
            )

            tables.append(result)

        schema = get_dataset_schema(dataset_id)

        relationships = detect_relationships(schema)

        saved_relationships = save_relationships(
            dataset_id,
            relationships,
        )

        return {
            "dataset_id": dataset_id,
            "dataset_name": dataset_name,
            "tables": tables,
            "table_count": len(tables),
            "relationships": relationships,
            "relationship_count": saved_relationships,
        }

    except Exception:
        raise