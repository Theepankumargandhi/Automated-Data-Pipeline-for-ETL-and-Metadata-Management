from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


def summarize_quality_metrics(dataframe: pd.DataFrame) -> dict[str, Any]:
    row_count = int(len(dataframe))
    column_count = int(len(dataframe.columns))
    total_cells = row_count * column_count
    null_cells = int(dataframe.isna().sum().sum()) if total_cells else 0

    metrics = {
        "row_count": row_count,
        "column_count": column_count,
        "null_cells": null_cells,
        "completeness_ratio": round(1 - (null_cells / total_cells), 4) if total_cells else 1.0,
        "duplicate_transaction_ids": int(dataframe["transaction_id"].duplicated().sum())
        if "transaction_id" in dataframe.columns
        else 0,
        "invalid_amount_rows": int((dataframe["gross_amount"] <= 0).sum())
        if "gross_amount" in dataframe.columns
        else 0,
        "missing_customer_dimensions": int(dataframe["customer_name"].isna().sum())
        if "customer_name" in dataframe.columns
        else 0,
        "missing_product_dimensions": int(dataframe["product_name"].isna().sum())
        if "product_name" in dataframe.columns
        else 0,
        "total_revenue": round(float(dataframe["gross_amount"].sum()), 2)
        if "gross_amount" in dataframe.columns and not dataframe.empty
        else 0.0,
        "average_order_value": round(float(dataframe["gross_amount"].mean()), 2)
        if "gross_amount" in dataframe.columns and not dataframe.empty
        else 0.0,
    }
    return metrics


def detect_amount_anomalies(
    dataframe: pd.DataFrame, value_column: str = "gross_amount"
) -> pd.DataFrame:
    if dataframe.empty or value_column not in dataframe.columns:
        return pd.DataFrame(columns=["transaction_id", "transaction_date", value_column, "anomaly_type"])

    series = dataframe[value_column].dropna()
    if series.nunique() < 2:
        return pd.DataFrame(columns=["transaction_id", "transaction_date", value_column, "anomaly_type"])

    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - (1.5 * iqr)
    upper_bound = q3 + (1.5 * iqr)

    anomalies = dataframe.loc[
        (dataframe[value_column] < lower_bound) | (dataframe[value_column] > upper_bound),
        ["transaction_id", "transaction_date", value_column],
    ].copy()
    anomalies["anomaly_type"] = "gross_amount_iqr_outlier"
    anomalies["lower_bound"] = round(float(lower_bound), 2)
    anomalies["upper_bound"] = round(float(upper_bound), 2)
    return anomalies


def detect_daily_revenue_anomalies(
    dataframe: pd.DataFrame,
    date_column: str = "transaction_date",
    value_column: str = "gross_amount",
) -> pd.DataFrame:
    empty_result = pd.DataFrame(
        columns=["transaction_id", date_column, value_column, "anomaly_type", "daily_total", "z_score"]
    )
    if dataframe.empty or date_column not in dataframe.columns or value_column not in dataframe.columns:
        return empty_result

    daily_totals = (
        dataframe.groupby(date_column, as_index=False)[value_column]
        .sum()
        .rename(columns={value_column: "daily_total"})
    )
    if len(daily_totals) < 5:
        return empty_result

    std_dev = daily_totals["daily_total"].std(ddof=0)
    if std_dev == 0 or pd.isna(std_dev):
        return empty_result

    mean_value = daily_totals["daily_total"].mean()
    daily_totals["z_score"] = (daily_totals["daily_total"] - mean_value) / std_dev
    flagged_days = daily_totals.loc[daily_totals["z_score"].abs() >= 2.0].copy()
    if flagged_days.empty:
        return empty_result

    flagged_lookup = flagged_days.set_index(date_column)
    anomalies = dataframe[dataframe[date_column].isin(flagged_lookup.index)].copy()
    anomalies = anomalies[["transaction_id", date_column, value_column]]
    anomalies["anomaly_type"] = "daily_revenue_zscore"
    anomalies["daily_total"] = anomalies[date_column].map(flagged_lookup["daily_total"])
    anomalies["z_score"] = anomalies[date_column].map(flagged_lookup["z_score"]).round(2)
    return anomalies


def generate_quality_outputs(
    dataframe: pd.DataFrame,
    report_path: Path,
    anomaly_path: Path,
) -> tuple[dict[str, Any], pd.DataFrame]:
    report_path.parent.mkdir(parents=True, exist_ok=True)
    anomaly_path.parent.mkdir(parents=True, exist_ok=True)

    quality_report = summarize_quality_metrics(dataframe)
    amount_anomalies = detect_amount_anomalies(dataframe)
    daily_anomalies = detect_daily_revenue_anomalies(dataframe)
    anomalies = pd.concat([amount_anomalies, daily_anomalies], ignore_index=True, sort=False)
    anomalies = anomalies.drop_duplicates(
        subset=["transaction_id", "anomaly_type"]
    ).sort_values(by=["transaction_date", "transaction_id"], na_position="last")

    quality_report["anomaly_count"] = int(len(anomalies))
    report_path.write_text(json.dumps(quality_report, indent=2), encoding="utf-8")
    anomalies.to_csv(anomaly_path, index=False)

    return quality_report, anomalies
