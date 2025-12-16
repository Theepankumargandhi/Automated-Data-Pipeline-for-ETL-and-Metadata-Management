from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def _serialize_value(value: Any) -> Any:
    if pd.isna(value):
        return None
    if isinstance(value, pd.Timestamp):
        return value.isoformat()
    if hasattr(value, "item"):
        return value.item()
    return value


def _column_profile(series: pd.Series) -> dict[str, Any]:
    profile = {
        "dtype": str(series.dtype),
        "null_count": int(series.isna().sum()),
        "non_null_count": int(series.notna().sum()),
        "distinct_count": int(series.nunique(dropna=True)),
        "sample_values": [_serialize_value(value) for value in series.dropna().head(3).tolist()],
    }

    if pd.api.types.is_numeric_dtype(series):
        non_null = series.dropna()
        if not non_null.empty:
            profile["min"] = _serialize_value(non_null.min())
            profile["max"] = _serialize_value(non_null.max())
            profile["mean"] = round(float(non_null.mean()), 2)

    if pd.api.types.is_datetime64_any_dtype(series):
        non_null = series.dropna()
        if not non_null.empty:
            profile["min"] = _serialize_value(non_null.min())
            profile["max"] = _serialize_value(non_null.max())

    return profile


def generate_metadata_catalog(
    datasets: dict[str, pd.DataFrame], output_path: Path
) -> dict[str, Any]:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    catalog: dict[str, Any] = {"datasets": {}}
    for dataset_name, dataframe in datasets.items():
        catalog["datasets"][dataset_name] = {
            "row_count": int(len(dataframe)),
            "column_count": int(len(dataframe.columns)),
            "columns": {
                column: _column_profile(dataframe[column]) for column in dataframe.columns
            },
        }

    output_path.write_text(json.dumps(catalog, indent=2), encoding="utf-8")
    return catalog
