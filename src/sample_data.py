from __future__ import annotations

from pathlib import Path

import pandas as pd


def ensure_sample_data(raw_dir: Path) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)

    customers_path = raw_dir / "customers.csv"
    products_path = raw_dir / "products.csv"
    transactions_path = raw_dir / "transactions.csv"

    if not customers_path.exists():
        customers = pd.DataFrame(
            [
                {"customer_id": "C001", "customer_name": "Alice Retail", "segment": "Retail", "region": "North"},
                {"customer_id": "C002", "customer_name": "Beacon Corp", "segment": "Enterprise", "region": "South"},
                {"customer_id": "C003", "customer_name": "Cedar Stores", "segment": "SMB", "region": "East"},
                {"customer_id": "C004", "customer_name": "Delta Office", "segment": "Retail", "region": "West"},
                {"customer_id": "C005", "customer_name": "Evergreen LLC", "segment": "Enterprise", "region": "Central"},
            ]
        )
        customers.to_csv(customers_path, index=False)

    if not products_path.exists():
        products = pd.DataFrame(
            [
                {"product_id": "P001", "product_name": "Laptop", "category": "Electronics"},
                {"product_id": "P002", "product_name": "Monitor", "category": "Electronics"},
                {"product_id": "P003", "product_name": "Keyboard", "category": "Accessories"},
                {"product_id": "P004", "product_name": "Office Chair", "category": "Furniture"},
                {"product_id": "P005", "product_name": "Standing Desk", "category": "Furniture"},
            ]
        )
        products.to_csv(products_path, index=False)

    if not transactions_path.exists():
        transactions = pd.DataFrame(
            [
                {
                    "transaction_id": "TXN-1001",
                    "customer_id": "C001",
                    "product_id": "P001",
                    "transaction_date": "2025-01-02",
                    "quantity": 1,
                    "unit_price": 1200.0,
                    "payment_method": "Card",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1002",
                    "customer_id": "C002",
                    "product_id": "P002",
                    "transaction_date": "2025-01-02",
                    "quantity": 2,
                    "unit_price": 300.0,
                    "payment_method": "Bank_Transfer",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1003",
                    "customer_id": "C003",
                    "product_id": "P003",
                    "transaction_date": "2025-01-03",
                    "quantity": 3,
                    "unit_price": 45.0,
                    "payment_method": "Cash",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1004",
                    "customer_id": "C004",
                    "product_id": "P004",
                    "transaction_date": "2025-01-03",
                    "quantity": 1,
                    "unit_price": 220.0,
                    "payment_method": "Wallet",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1004",
                    "customer_id": "C004",
                    "product_id": "P004",
                    "transaction_date": "2025-01-03",
                    "quantity": 1,
                    "unit_price": 220.0,
                    "payment_method": "Wallet",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1005",
                    "customer_id": "C005",
                    "product_id": "P005",
                    "transaction_date": "2025-01-04",
                    "quantity": -1,
                    "unit_price": 450.0,
                    "payment_method": "Card",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1006",
                    "customer_id": "C001",
                    "product_id": "P002",
                    "transaction_date": "2025-01-05",
                    "quantity": 2,
                    "unit_price": 0.0,
                    "payment_method": "Card",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1007",
                    "customer_id": "C002",
                    "product_id": "P001",
                    "transaction_date": "2025/01/06",
                    "quantity": 1,
                    "unit_price": 1250.0,
                    "payment_method": None,
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1008",
                    "customer_id": "C003",
                    "product_id": "P004",
                    "transaction_date": "2025-13-07",
                    "quantity": 1,
                    "unit_price": 200.0,
                    "payment_method": "Cash",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1009",
                    "customer_id": "C004",
                    "product_id": "P005",
                    "transaction_date": "2025-01-08",
                    "quantity": 2,
                    "unit_price": 500.0,
                    "payment_method": "Bank_Transfer",
                    "order_status": "Pending",
                },
                {
                    "transaction_id": "TXN-1010",
                    "customer_id": "C005",
                    "product_id": "P003",
                    "transaction_date": "2025-01-09",
                    "quantity": 4,
                    "unit_price": 48.0,
                    "payment_method": "Wallet",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1011",
                    "customer_id": "C001",
                    "product_id": "P001",
                    "transaction_date": "2025-01-10",
                    "quantity": 1,
                    "unit_price": 5000.0,
                    "payment_method": "Card",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1012",
                    "customer_id": None,
                    "product_id": "P002",
                    "transaction_date": "2025-01-11",
                    "quantity": 1,
                    "unit_price": 310.0,
                    "payment_method": "Card",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1013",
                    "customer_id": "C002",
                    "product_id": "P002",
                    "transaction_date": "2025-01-12",
                    "quantity": 1,
                    "unit_price": 310.0,
                    "payment_method": "Cash",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1014",
                    "customer_id": "C003",
                    "product_id": "P005",
                    "transaction_date": "2025-01-13",
                    "quantity": 1,
                    "unit_price": 475.0,
                    "payment_method": "Card",
                    "order_status": "Refunded",
                },
                {
                    "transaction_id": "TXN-1015",
                    "customer_id": "C004",
                    "product_id": "P003",
                    "transaction_date": "2025-01-14",
                    "quantity": 10,
                    "unit_price": 47.0,
                    "payment_method": "Cash",
                    "order_status": "Completed",
                },
                {
                    "transaction_id": "TXN-1016",
                    "customer_id": "C005",
                    "product_id": "P001",
                    "transaction_date": "2025-01-15",
                    "quantity": 1,
                    "unit_price": 1190.0,
                    "payment_method": "Bank_Transfer",
                    "order_status": "Completed",
                },
            ]
        )
        transactions.to_csv(transactions_path, index=False)
