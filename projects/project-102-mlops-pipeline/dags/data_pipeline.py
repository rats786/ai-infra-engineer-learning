"""Airflow DAG for ingestion, validation, and preprocessing."""

from __future__ import annotations

import os
from datetime import datetime, timedelta

import pandas as pd
from airflow import DAG
from airflow.operators.python import PythonOperator

from src.data.ingestion import CSVDataSource, DataIngestionPipeline
from src.data.preprocessing import split_and_preprocess
from src.data.validation import DataValidator


DEFAULT_ARGS = {
    "owner": "mlops-team",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
    "execution_timeout": timedelta(hours=1),
}


def ingest_raw_data(**context: object) -> dict[str, object]:
    source_path = os.getenv(
        "DATA_SOURCE_PATH", "/opt/airflow/data/examples/customer_sample.csv"
    )
    raw_dir = os.getenv("RAW_DATA_DIR", "/opt/airflow/data/raw")
    output_path = os.path.join(raw_dir, f"customer_{context['ds']}.csv")

    pipeline = DataIngestionPipeline()
    pipeline.add_source(CSVDataSource({"file_path": source_path}))
    return pipeline.run(output_path)


def validate_data_quality(**context: object) -> dict[str, object]:
    metadata = context["ti"].xcom_pull(task_ids="ingest_raw_data")
    frame = pd.read_csv(metadata["output_path"])
    validator = DataValidator(
        {"max_missing_percentage": float(os.getenv("MAX_MISSING_PERCENTAGE", "5"))}
    )
    return validator.run_validation(
        frame,
        {
            "schema": {
                "age": "int64",
                "annual_income": "int64",
                "account_tenure_months": "int64",
                "region": "object",
                "target": "int64",
            },
            "required_columns": [
                "age",
                "annual_income",
                "account_tenure_months",
                "region",
                "target",
            ],
            "ranges": {
                "age": (18, 100),
                "annual_income": (0, 1_000_000),
                "account_tenure_months": (0, 1200),
                "target": (0, 1),
            },
        },
        report_path=os.path.join(
            os.getenv("PROCESSED_DATA_DIR", "/opt/airflow/data/processed"),
            f"validation_{context['ds']}.json",
        ),
    )


def preprocess_data(**context: object) -> dict[str, object]:
    metadata = context["ti"].xcom_pull(task_ids="ingest_raw_data")
    processed_dir = os.getenv("PROCESSED_DATA_DIR", "/opt/airflow/data/processed")
    return split_and_preprocess(
        input_path=metadata["output_path"],
        output_dir=os.path.join(processed_dir, context["ds"]),
        artifacts_dir=os.path.join(
            os.getenv("MODELS_DIR", "/opt/airflow/models"), "preprocessing"
        ),
        target_column=os.getenv("TARGET_COLUMN", "target"),
        random_seed=int(os.getenv("RANDOM_SEED", "42")),
    )


with DAG(
    dag_id="data_pipeline",
    default_args=DEFAULT_ARGS,
    description="Ingest, validate, split, and preprocess project data",
    schedule="0 2 * * *",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["mlops", "data"],
    max_active_runs=1,
) as dag:
    ingest_task = PythonOperator(
        task_id="ingest_raw_data",
        python_callable=ingest_raw_data,
    )
    validate_task = PythonOperator(
        task_id="validate_data_quality",
        python_callable=validate_data_quality,
    )
    preprocess_task = PythonOperator(
        task_id="preprocess_data",
        python_callable=preprocess_data,
    )

    ingest_task >> validate_task >> preprocess_task
