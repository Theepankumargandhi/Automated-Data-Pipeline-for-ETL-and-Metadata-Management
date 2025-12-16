from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class PipelinePaths:
    root_dir: Path = ROOT_DIR
    raw_dir: Path = ROOT_DIR / "data" / "raw"
    artifact_dir: Path = ROOT_DIR / "artifacts"
    log_path: Path = ROOT_DIR / "artifacts" / "logs" / "pipeline.log"
    metadata_path: Path = ROOT_DIR / "artifacts" / "metadata" / "catalog.json"
    schema_report_path: Path = ROOT_DIR / "artifacts" / "reports" / "schema_report.json"
    quality_report_path: Path = ROOT_DIR / "artifacts" / "reports" / "quality_report.json"
    anomaly_report_path: Path = ROOT_DIR / "artifacts" / "reports" / "anomalies.csv"
    run_summary_path: Path = ROOT_DIR / "artifacts" / "reports" / "run_summary.json"
    fact_export_path: Path = ROOT_DIR / "artifacts" / "exports" / "fact_sales.csv"
    warehouse_path: Path = ROOT_DIR / "warehouse.db"
    mlflow_dir: Path = ROOT_DIR / "mlruns"


PATHS = PipelinePaths()

REQUIRED_DIRECTORIES = (
    PATHS.raw_dir,
    PATHS.artifact_dir,
    PATHS.log_path.parent,
    PATHS.metadata_path.parent,
    PATHS.schema_report_path.parent,
    PATHS.fact_export_path.parent,
    PATHS.mlflow_dir,
)

ALLOWED_PAYMENT_METHODS = {
    "bank_transfer",
    "card",
    "cash",
    "unknown",
    "wallet",
}

ALLOWED_ORDER_STATUSES = {
    "completed",
    "pending",
    "refunded",
}

EXPECTED_SCHEMAS = {
    "transactions_clean": {
        "columns": {
            "transaction_id": "string",
            "customer_id": "string",
            "product_id": "string",
            "transaction_date": "datetime",
            "quantity": "integer",
            "unit_price": "float",
            "payment_method": "string",
            "order_status": "string",
            "gross_amount": "float",
        },
        "not_null": [
            "transaction_id",
            "customer_id",
            "product_id",
            "transaction_date",
            "quantity",
            "unit_price",
            "gross_amount",
        ],
        "unique": ["transaction_id"],
        "allowed_values": {
            "payment_method": ALLOWED_PAYMENT_METHODS,
            "order_status": ALLOWED_ORDER_STATUSES,
        },
        "minimums": {
            "quantity": 1,
            "unit_price": 0.01,
            "gross_amount": 0.01,
        },
    },
    "fact_sales": {
        "columns": {
            "transaction_id": "string",
            "transaction_date": "datetime",
            "customer_id": "string",
            "customer_name": "string",
            "segment": "string",
            "region": "string",
            "product_id": "string",
            "product_name": "string",
            "category": "string",
            "quantity": "integer",
            "unit_price": "float",
            "gross_amount": "float",
            "payment_method": "string",
            "order_status": "string",
        },
        "not_null": [
            "transaction_id",
            "transaction_date",
            "customer_id",
            "customer_name",
            "product_id",
            "product_name",
            "quantity",
            "unit_price",
            "gross_amount",
        ],
        "unique": ["transaction_id"],
        "allowed_values": {
            "payment_method": ALLOWED_PAYMENT_METHODS,
            "order_status": ALLOWED_ORDER_STATUSES,
        },
        "minimums": {
            "quantity": 1,
            "unit_price": 0.01,
            "gross_amount": 0.01,
        },
    },
}
