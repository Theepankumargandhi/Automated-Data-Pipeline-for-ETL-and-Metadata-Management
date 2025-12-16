from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from src.config import EXPECTED_SCHEMAS, PATHS, REQUIRED_DIRECTORIES
from src.logging_utils import configure_logging
from src.metadata import generate_metadata_catalog
from src.quality import generate_quality_outputs
from src.sample_data import ensure_sample_data
from src.schema import validate_datasets

try:
    import mlflow
except ImportError:  # pragma: no cover
    mlflow = None


def _ensure_directories() -> None:
    for directory in REQUIRED_DIRECTORIES:
        directory.mkdir(parents=True, exist_ok=True)


def _normalize_string_columns(dataframe: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    for column in columns:
        if column in dataframe.columns:
            dataframe[column] = dataframe[column].astype("string").str.strip()
    return dataframe


def extract_source_data(logger) -> dict[str, pd.DataFrame]:
    ensure_sample_data(PATHS.raw_dir)

    datasets = {
        "customers": pd.read_csv(PATHS.raw_dir / "customers.csv"),
        "products": pd.read_csv(PATHS.raw_dir / "products.csv"),
        "transactions_raw": pd.read_csv(PATHS.raw_dir / "transactions.csv"),
    }
    logger.info(
        "Extracted raw datasets: customers=%s, products=%s, transactions=%s",
        len(datasets["customers"]),
        len(datasets["products"]),
        len(datasets["transactions_raw"]),
    )
    return datasets


def clean_dimensions(customers: pd.DataFrame, products: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    customers = customers.copy()
    products = products.copy()

    customers.columns = customers.columns.str.strip().str.lower()
    products.columns = products.columns.str.strip().str.lower()

    customers = _normalize_string_columns(
        customers, ["customer_id", "customer_name", "segment", "region"]
    )
    products = _normalize_string_columns(products, ["product_id", "product_name", "category"])

    customers["customer_id"] = customers["customer_id"].str.upper()
    products["product_id"] = products["product_id"].str.upper()

    return customers.astype("object"), products.astype("object")


def clean_transactions(transactions: pd.DataFrame, logger) -> tuple[pd.DataFrame, dict[str, int]]:
    cleaned = transactions.copy()
    cleaned.columns = cleaned.columns.str.strip().str.lower()
    cleaned = _normalize_string_columns(
        cleaned,
        [
            "transaction_id",
            "customer_id",
            "product_id",
            "payment_method",
            "order_status",
            "transaction_date",
        ],
    )

    input_rows = len(cleaned)
    duplicate_rows_removed = int(cleaned.duplicated(subset=["transaction_id"]).sum())
    cleaned = cleaned.drop_duplicates(subset=["transaction_id"], keep="first")

    cleaned["transaction_id"] = cleaned["transaction_id"].str.upper()
    cleaned["customer_id"] = cleaned["customer_id"].str.upper()
    cleaned["product_id"] = cleaned["product_id"].str.upper()
    cleaned["payment_method"] = cleaned["payment_method"].fillna("unknown").str.lower()
    cleaned["order_status"] = cleaned["order_status"].fillna("completed").str.lower()

    cleaned["quantity"] = pd.to_numeric(cleaned["quantity"], errors="coerce")
    cleaned["unit_price"] = pd.to_numeric(cleaned["unit_price"], errors="coerce")
    cleaned["transaction_date"] = pd.to_datetime(cleaned["transaction_date"], errors="coerce")

    invalid_date_rows = int(cleaned["transaction_date"].isna().sum())
    missing_key_rows = int(
        cleaned[["transaction_id", "customer_id", "product_id"]].isna().any(axis=1).sum()
    )
    non_positive_value_rows = int(
        ((cleaned["quantity"] <= 0) | (cleaned["unit_price"] <= 0)).fillna(True).sum()
    )

    valid_mask = (
        cleaned["transaction_date"].notna()
        & cleaned[["transaction_id", "customer_id", "product_id"]].notna().all(axis=1)
        & (cleaned["quantity"] > 0)
        & (cleaned["unit_price"] > 0)
    )
    cleaned = cleaned.loc[valid_mask].copy()

    cleaned["quantity"] = cleaned["quantity"].astype("int64")
    cleaned["unit_price"] = cleaned["unit_price"].astype("float64")
    cleaned["gross_amount"] = (cleaned["quantity"] * cleaned["unit_price"]).astype("float64")

    cleaned = cleaned[
        [
            "transaction_id",
            "customer_id",
            "product_id",
            "transaction_date",
            "quantity",
            "unit_price",
            "payment_method",
            "order_status",
            "gross_amount",
        ]
    ].reset_index(drop=True)

    logger.info(
        "Cleaned transactions: input_rows=%s, cleaned_rows=%s, duplicates_removed=%s, invalid_dates=%s, missing_keys=%s, non_positive_values=%s",
        input_rows,
        len(cleaned),
        duplicate_rows_removed,
        invalid_date_rows,
        missing_key_rows,
        non_positive_value_rows,
    )

    metrics = {
        "input_rows": int(input_rows),
        "cleaned_rows": int(len(cleaned)),
        "duplicate_rows_removed": duplicate_rows_removed,
        "invalid_date_rows": invalid_date_rows,
        "missing_key_rows": missing_key_rows,
        "non_positive_value_rows": non_positive_value_rows,
    }
    return cleaned, metrics


def load_warehouse(
    customers: pd.DataFrame,
    products: pd.DataFrame,
    transactions_clean: pd.DataFrame,
    logger,
) -> pd.DataFrame:
    if PATHS.warehouse_path.exists():
        PATHS.warehouse_path.unlink()

    with sqlite3.connect(PATHS.warehouse_path) as connection:
        customers.to_sql("customers", connection, index=False, if_exists="replace")
        products.to_sql("products", connection, index=False, if_exists="replace")
        transactions_clean.to_sql("transactions_clean", connection, index=False, if_exists="replace")

        connection.executescript(
            """
            DROP TABLE IF EXISTS fact_sales;
            CREATE TABLE fact_sales AS
            SELECT
                t.transaction_id,
                t.transaction_date,
                t.customer_id,
                c.customer_name,
                c.segment,
                c.region,
                t.product_id,
                p.product_name,
                p.category,
                t.quantity,
                t.unit_price,
                t.gross_amount,
                t.payment_method,
                t.order_status
            FROM transactions_clean t
            LEFT JOIN customers c ON t.customer_id = c.customer_id
            LEFT JOIN products p ON t.product_id = p.product_id;

            DROP VIEW IF EXISTS sales_summary;
            CREATE VIEW sales_summary AS
            SELECT
                transaction_date,
                region,
                category,
                COUNT(*) AS transaction_count,
                ROUND(SUM(gross_amount), 2) AS revenue
            FROM fact_sales
            GROUP BY transaction_date, region, category;
            """
        )

        fact_sales = pd.read_sql_query(
            "SELECT * FROM fact_sales ORDER BY transaction_date, transaction_id",
            connection,
            parse_dates=["transaction_date"],
        )

    fact_sales["quantity"] = fact_sales["quantity"].astype("int64")
    fact_sales["unit_price"] = fact_sales["unit_price"].astype("float64")
    fact_sales["gross_amount"] = fact_sales["gross_amount"].astype("float64")

    fact_sales.to_csv(PATHS.fact_export_path, index=False)
    logger.info(
        "Loaded warehouse.db and created SQL-integrated fact_sales table with %s rows",
        len(fact_sales),
    )
    return fact_sales


def _write_run_summary(summary: dict[str, Any]) -> None:
    PATHS.run_summary_path.write_text(json.dumps(summary, indent=2, default=str), encoding="utf-8")


def _track_with_mlflow(
    run_name: str,
    params: dict[str, Any],
    metrics: dict[str, float],
    logger,
) -> bool:
    if mlflow is None:
        logger.warning("mlflow is not installed; skipping MLflow tracking.")
        return False

    mlflow.set_tracking_uri(PATHS.mlflow_dir.resolve().as_uri())
    with mlflow.start_run(run_name=run_name):
        mlflow.set_tag("project", "Automated Data Pipeline for ETL and Metadata Management")
        mlflow.set_tag("pipeline_type", "ETL + metadata + quality monitoring")

        mlflow.log_params({key: str(value) for key, value in params.items()})
        for metric_name, metric_value in metrics.items():
            mlflow.log_metric(metric_name, float(metric_value))

        for artifact_path in [
            PATHS.metadata_path,
            PATHS.schema_report_path,
            PATHS.quality_report_path,
            PATHS.anomaly_report_path,
            PATHS.fact_export_path,
            PATHS.warehouse_path,
            PATHS.log_path,
            PATHS.run_summary_path,
        ]:
            if artifact_path.exists():
                mlflow.log_artifact(str(artifact_path))

    logger.info("Logged pipeline run to MLflow at %s", PATHS.mlflow_dir)
    return True


def main() -> None:
    _ensure_directories()
    logger = configure_logging(PATHS.log_path)
    run_started_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    run_name = f"etl-run-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"

    logger.info("Starting %s", run_name)

    raw_datasets = extract_source_data(logger)
    customers, products = clean_dimensions(raw_datasets["customers"], raw_datasets["products"])
    transactions_clean, cleaning_metrics = clean_transactions(raw_datasets["transactions_raw"], logger)
    fact_sales = load_warehouse(customers, products, transactions_clean, logger)

    metadata_catalog = generate_metadata_catalog(
        {
            "customers": customers,
            "products": products,
            "transactions_raw": raw_datasets["transactions_raw"],
            "transactions_clean": transactions_clean,
            "fact_sales": fact_sales,
        },
        PATHS.metadata_path,
    )
    logger.info("Generated metadata catalog at %s", PATHS.metadata_path)

    schema_report = validate_datasets(
        {
            "transactions_clean": transactions_clean,
            "fact_sales": fact_sales,
        },
        EXPECTED_SCHEMAS,
        PATHS.schema_report_path,
    )
    logger.info("Generated schema validation report at %s", PATHS.schema_report_path)

    quality_report, anomalies = generate_quality_outputs(
        fact_sales,
        PATHS.quality_report_path,
        PATHS.anomaly_report_path,
    )
    logger.info(
        "Generated quality report with %s anomalies at %s",
        len(anomalies),
        PATHS.anomaly_report_path,
    )

    mlflow_metrics = {
        "input_rows": cleaning_metrics["input_rows"],
        "cleaned_rows": cleaning_metrics["cleaned_rows"],
        "duplicate_rows_removed": cleaning_metrics["duplicate_rows_removed"],
        "invalid_date_rows": cleaning_metrics["invalid_date_rows"],
        "missing_key_rows": cleaning_metrics["missing_key_rows"],
        "non_positive_value_rows": cleaning_metrics["non_positive_value_rows"],
        "schema_passed": 1 if schema_report["passed"] else 0,
        "quality_anomaly_count": quality_report["anomaly_count"],
        "total_revenue": quality_report["total_revenue"],
    }
    mlflow_params = {
        "source_tables": 3,
        "curated_tables": 1,
        "warehouse_path": PATHS.warehouse_path.name,
        "metadata_catalog": PATHS.metadata_path.name,
    }

    run_summary = {
        "pipeline_name": "Automated Data Pipeline for ETL and Metadata Management",
        "run_name": run_name,
        "run_started_at_utc": run_started_at,
        "cleaning_metrics": cleaning_metrics,
        "schema_passed": schema_report["passed"],
        "quality_report": quality_report,
        "metadata_datasets": sorted(metadata_catalog["datasets"].keys()),
        "artifacts": {
            "metadata_catalog": str(PATHS.metadata_path),
            "schema_report": str(PATHS.schema_report_path),
            "quality_report": str(PATHS.quality_report_path),
            "anomaly_report": str(PATHS.anomaly_report_path),
            "warehouse": str(PATHS.warehouse_path),
            "fact_export": str(PATHS.fact_export_path),
            "log_file": str(PATHS.log_path),
        },
    }
    _write_run_summary(run_summary)

    mlflow_enabled = _track_with_mlflow(run_name, mlflow_params, mlflow_metrics, logger)
    logger.info("Pipeline complete. MLflow enabled=%s", mlflow_enabled)


if __name__ == "__main__":
    main()
