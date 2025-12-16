# Automated Data Pipeline for ETL and Metadata Management

This project is a portfolio-ready data engineering workflow designed to support resume bullets around automated ETL, metadata management, schema validation, data-quality monitoring, anomaly detection, and MLflow lifecycle tracking.

## Resume alignment

- Built an automated ETL pipeline using Python, Pandas, and SQL to extract, clean, and integrate raw transactional data into an analytics-ready warehouse table.
- Developed a metadata catalog and schema validation checks to document dataset structure and enforce data consistency.
- Implemented data-quality monitoring with structured logging and anomaly detection to make pipeline runs traceable and reproducible.
- Integrated the pipeline with MLflow so each execution logs parameters, metrics, and artifacts for lifecycle tracking.

## What the project does

1. Creates demo raw transactional, customer, and product data if source files are missing.
2. Extracts raw CSV files with Pandas.
3. Cleans duplicates, invalid dates, missing keys, and non-positive transaction values.
4. Loads curated tables into SQLite and uses SQL joins to build a `fact_sales` table.
5. Generates a metadata catalog for source and curated datasets.
6. Validates schema rules for cleaned and integrated tables.
7. Produces data-quality metrics, anomaly reports, and execution logs.
8. Tracks pipeline runs and artifacts in MLflow.

## Project structure

```text
.
|-- data/raw/                # Raw source CSV files
|-- artifacts/
|   |-- exports/             # Curated CSV exports
|   |-- logs/                # Pipeline execution log
|   |-- metadata/            # Metadata catalog JSON
|   `-- reports/             # Schema, quality, and run summary reports
|-- src/
|   |-- config.py
|   |-- logging_utils.py
|   |-- metadata.py
|   |-- pipeline.py
|   |-- quality.py
|   |-- sample_data.py
|   `-- schema.py
|-- tests/
|   |-- test_quality.py
|   `-- test_schema.py
|-- requirements.txt
`-- run_pipeline.py
```

## Run locally

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python run_pipeline.py
```

## Outputs

- `warehouse.db`: SQLite warehouse with curated tables and SQL-integrated `fact_sales`
- `artifacts/metadata/catalog.json`: metadata catalog for raw and curated datasets
- `artifacts/reports/schema_report.json`: schema validation results
- `artifacts/reports/quality_report.json`: data-quality summary metrics
- `artifacts/reports/anomalies.csv`: anomaly detection results
- `artifacts/reports/run_summary.json`: end-to-end pipeline execution summary
- `artifacts/logs/pipeline.log`: traceable execution log
- `mlruns/`: MLflow run history and artifacts

## Suggested resume wording

Use the project title as-is and adjust the scope based on your audience:

- Automated Data Pipeline for ETL and Metadata Management
- Built an automated ETL pipeline with Python, Pandas, SQL, metadata cataloging, schema validation, data-quality monitoring, anomaly detection, and MLflow tracking.
