from backend.ingestion.file_loader import load_dataset
from backend.ingestion.schema_detector import detect_schema


file_path = "data/uploads/test_dataset.csv"

dataframe = load_dataset(file_path)

print("\nDATASET")
print(f"Rows: {len(dataframe)}")
print(f"Columns: {len(dataframe.columns)}")

print("\nSCHEMA")

for column in detect_schema(dataframe):
    print(
        f"{column['ordinal_position']}. "
        f"{column['column_name']} | "
        f"{column['data_type']} | "
        f"nullable={column['nullable']} | "
        f"samples={column['sample_values']}"
    )
    