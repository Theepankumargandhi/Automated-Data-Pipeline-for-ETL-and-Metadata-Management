import pandas as pd

from src.config import EXPECTED_SCHEMAS
from src.schema import validate_schema


def test_validate_schema_passes_for_clean_transactions() -> None:
    dataframe = pd.DataFrame(
        {
            "transaction_id": ["TXN-1", "TXN-2"],
            "customer_id": ["C001", "C002"],
            "product_id": ["P001", "P002"],
            "transaction_date": pd.to_datetime(["2025-01-01", "2025-01-02"]),
            "quantity": [1, 2],
            "unit_price": [100.0, 150.0],
            "payment_method": ["card", "cash"],
            "order_status": ["completed", "pending"],
            "gross_amount": [100.0, 300.0],
        }
    )

    report = validate_schema(
        dataframe, "transactions_clean", EXPECTED_SCHEMAS["transactions_clean"]
    )

    assert report["passed"] is True


def test_validate_schema_flags_missing_columns() -> None:
    dataframe = pd.DataFrame(
        {
            "transaction_id": ["TXN-1"],
            "customer_id": ["C001"],
            "product_id": ["P001"],
            "transaction_date": pd.to_datetime(["2025-01-01"]),
            "quantity": [1],
            "unit_price": [100.0],
            "payment_method": ["card"],
            "order_status": ["completed"],
        }
    )

    report = validate_schema(
        dataframe, "transactions_clean", EXPECTED_SCHEMAS["transactions_clean"]
    )

    assert report["passed"] is False
    assert any(
        check["check"] == "required_column"
        and check["column"] == "gross_amount"
        and check["passed"] is False
        for check in report["checks"]
    )
