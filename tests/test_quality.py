import pandas as pd

from src.quality import detect_amount_anomalies, summarize_quality_metrics


def test_detect_amount_anomalies_flags_outlier() -> None:
    dataframe = pd.DataFrame(
        {
            "transaction_id": ["TXN-1", "TXN-2", "TXN-3", "TXN-4"],
            "transaction_date": pd.to_datetime(
                ["2025-01-01", "2025-01-02", "2025-01-03", "2025-01-04"]
            ),
            "gross_amount": [100.0, 110.0, 120.0, 5000.0],
        }
    )

    anomalies = detect_amount_anomalies(dataframe)

    assert "TXN-4" in anomalies["transaction_id"].tolist()


def test_summarize_quality_metrics_counts_duplicates_and_invalid_amounts() -> None:
    dataframe = pd.DataFrame(
        {
            "transaction_id": ["TXN-1", "TXN-1", "TXN-2"],
            "gross_amount": [100.0, 100.0, 0.0],
            "customer_name": ["Alice", "Alice", "Bob"],
            "product_name": ["Laptop", "Laptop", "Monitor"],
        }
    )

    metrics = summarize_quality_metrics(dataframe)

    assert metrics["duplicate_transaction_ids"] == 1
    assert metrics["invalid_amount_rows"] == 1
