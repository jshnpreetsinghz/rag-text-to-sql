import pandas as pd


def detect_schema(dataframe: pd.DataFrame) -> list[dict]:
    schema = []

    for position, column in enumerate(
        dataframe.columns,
        start=1,
    ):
        series = dataframe[column]

        sample_values = (
            series
            .dropna()
            .astype(str)
            .drop_duplicates()
            .head(5)
            .tolist()
        )

        schema.append(
            {
                "column_name": str(column),
                "data_type": str(series.dtype),
                "ordinal_position": position,
                "nullable": bool(series.isna().any()),
                "sample_values": sample_values,
            }
        )

    return schema