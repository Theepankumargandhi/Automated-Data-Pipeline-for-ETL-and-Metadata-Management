from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def _dtype_matches(series: pd.Series, expected_type: str) -> bool:
    if expected_type == "string":
        return pd.api.types.is_object_dtype(series) or pd.api.types.is_string_dtype(series)
    if expected_type == "integer":
        return pd.api.types.is_integer_dtype(series)
    if expected_type == "float":
        return pd.api.types.is_float_dtype(series) or pd.api.types.is_integer_dtype(series)
    if expected_type == "datetime":
        return pd.api.types.is_datetime64_any_dtype(series)
    return False


def validate_schema(
    dataframe: pd.DataFrame, dataset_name: str, expectation: dict[str, Any]
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []

    for column, expected_type in expectation.get("columns", {}).items():
        exists = column in dataframe.columns
        checks.append(
            {
                "check": "required_column",
                "column": column,
                "passed": exists,
                "expected": expected_type,
                "actual": str(dataframe[column].dtype) if exists else "missing",
            }
        )
        if exists:
            checks.append(
                {
                    "check": "dtype",
                    "column": column,
                    "passed": _dtype_matches(dataframe[column], expected_type),
                    "expected": expected_type,
                    "actual": str(dataframe[column].dtype),
                }
            )

    for column in expectation.get("not_null", []):
        passed = column in dataframe.columns and dataframe[column].notna().all()
        checks.append(
            {
                "check": "not_null",
                "column": column,
                "passed": bool(passed),
                "failed_rows": int(dataframe[column].isna().sum()) if column in dataframe.columns else len(dataframe),
            }
        )

    for column in expectation.get("unique", []):
        passed = column in dataframe.columns and dataframe[column].is_unique
        duplicate_count = 0
        if column in dataframe.columns:
            duplicate_count = int(dataframe[column].duplicated().sum())
        checks.append(
            {
                "check": "unique",
                "column": column,
                "passed": bool(passed),
                "duplicate_count": duplicate_count,
            }
        )

    for column, allowed_values in expectation.get("allowed_values", {}).items():
        normalized_allowed = {str(value).lower() for value in allowed_values}
        if column in dataframe.columns:
            observed_values = {str(value).lower() for value in dataframe[column].dropna().unique()}
            unexpected_values = sorted(observed_values - normalized_allowed)
            passed = not unexpected_values
        else:
            unexpected_values = ["missing_column"]
            passed = False
        checks.append(
            {
                "check": "allowed_values",
                "column": column,
                "passed": passed,
                "unexpected_values": unexpected_values,
            }
        )

    for column, minimum_value in expectation.get("minimums", {}).items():
        if column in dataframe.columns:
            failed_rows = int((dataframe[column] < minimum_value).sum())
            passed = failed_rows == 0
        else:
            failed_rows = len(dataframe)
            passed = False
        checks.append(
            {
                "check": "minimum_value",
                "column": column,
                "passed": passed,
                "minimum": minimum_value,
                "failed_rows": failed_rows,
            }
        )

    return {
        "dataset_name": dataset_name,
        "passed": all(check["passed"] for check in checks),
        "check_count": len(checks),
        "checks": checks,
    }


def validate_datasets(
    datasets: dict[str, pd.DataFrame],
    expectations: dict[str, dict[str, Any]],
    output_path: Path,
) -> dict[str, Any]:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    reports = {
        dataset_name: validate_schema(dataframe, dataset_name, expectations[dataset_name])
        for dataset_name, dataframe in datasets.items()
        if dataset_name in expectations
    }

    summary = {
        "passed": all(report["passed"] for report in reports.values()),
        "datasets": reports,
    }
    output_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary
