from pathlib import Path

import pandas as pd


SUPPORTED_EXTENSIONS = {".csv", ".xlsx"}


def load_dataset(file_path: str) -> pd.DataFrame:
    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"Dataset not found: {path}")

    extension = path.suffix.lower()

    if extension == ".csv":
        dataframe = pd.read_csv(path)

    elif extension == ".xlsx":
        dataframe = pd.read_excel(path)

    else:
        raise ValueError(
            f"Unsupported file type: {extension}. "
            f"Supported types: {', '.join(sorted(SUPPORTED_EXTENSIONS))}"
        )

    if dataframe.empty:
        raise ValueError("Dataset is empty.")

    return dataframe


def get_dataset_name(file_name: str) -> str:
    """
    Convert an uploaded filename into a safe dataset name.

    Example:
        students.csv -> students
        My Students.xlsx -> my_students
    """

    name = Path(file_name).stem.strip().lower()

    safe_name = "".join(
        character if character.isalnum() else "_"
        for character in name
    )

    safe_name = "_".join(
        part for part in safe_name.split("_") if part
    )

    if not safe_name:
        raise ValueError("Could not derive a valid dataset name from filename.")

    return safe_name[:200]