"""Airflow DAG that trains, evaluates, and conditionally registers a model."""

from __future__ import annotations

import os
from datetime import datetime, timedelta
from pathlib import Path

from airflow import DAG
from airflow.operators.python import BranchPythonOperator, PythonOperator

from src.training.evaluate import evaluate_model
from src.training.register import register_and_promote
from src.training.tracking import log_training_run
from src.training.train import ModelTrainer

DEFAULT_ARGS = {
    "owner": "mlops-team",
    "depends_on_past": False,
    "retries": 1,
    "retry_delay": timedelta(minutes=2),
    "execution_timeout": timedelta(hours=1),
}


def find_latest_splits(processed_dir: str) -> dict[str, str]:
    """Return the newest dated directory that holds all three processed splits."""
    candidates = sorted(
        (path for path in Path(processed_dir).glob("*")
         if path.is_dir() and not path.name.startswith(".")),
        reverse=True,
    )
    for directory in candidates:
        paths = {
            "train_path": directory / "train.csv",
            "validation_path": directory / "validation.csv",
            "test_path": directory / "test.csv",
        }
        artifacts = directory / "preprocessing"
        required_artifacts = (
            "preprocessing_pipeline.joblib", "feature_names.json",
            "preprocessing_config.json",
        )
        if all(path.is_file() for path in paths.values()) and all(
            (artifacts / name).is_file() for name in required_artifacts
        ):
            return {key: str(value) for key, value in paths.items()}
    raise FileNotFoundError(
        f"No processed splits with matching preprocessing artifacts found under {processed_dir}. "
        "Run the data_pipeline DAG first."
    )


def load_data(**context: object) -> dict[str, str]:
    return find_latest_splits(
        os.getenv("PROCESSED_DATA_DIR", "/opt/airflow/data/processed")
    )


def train_and_evaluate(**context: object) -> dict[str, object]:
    splits = context["ti"].xcom_pull(task_ids="load_data")
    trainer = ModelTrainer(
        {
            "model_type": os.getenv("MODEL_TYPE", "random_forest"),
            "hyperparameters": {
                "n_estimators": int(os.getenv("N_ESTIMATORS", "100")),
                "max_depth": int(os.getenv("MAX_DEPTH", "10")),
            }
            if os.getenv("MODEL_TYPE", "random_forest") == "random_forest"
            else {},
            "random_seed": int(os.getenv("RANDOM_SEED", "42")),
        }
    )
    training = trainer.train_from_path(splits["train_path"])
    evaluation = evaluate_model(
        trainer, splits["validation_path"], splits["test_path"]
    )
    run = log_training_run(
        trainer,
        evaluation["metrics"],
        preprocessing_dir=Path(splits["train_path"]).parent / "preprocessing",
        run_name=f"training_{context['ds']}",
        tags={"data_split_dir": str(Path(splits["train_path"]).parent.name)},
        extra_params={"train_rows": training["train_rows"]},
    )
    return {**run, "metrics": evaluation["metrics"]}


def decide_promotion(**context: object) -> str:
    result = context["ti"].xcom_pull(task_ids="train_and_evaluate")
    threshold = float(os.getenv("MODEL_PROMOTION_THRESHOLD", "0.85"))
    if result["metrics"]["test_accuracy"] >= threshold:
        return "register_model"
    return "skip_registration"


def register_model(**context: object) -> dict[str, object]:
    result = context["ti"].xcom_pull(task_ids="train_and_evaluate")
    return register_and_promote(
        run_id=result["run_id"], test_metric=result["metrics"]["test_accuracy"]
    )


def skip_registration(**context: object) -> dict[str, object]:
    result = context["ti"].xcom_pull(task_ids="train_and_evaluate")
    return {"registered": False, "run_id": result["run_id"]}


with DAG(
    dag_id="training_pipeline",
    default_args=DEFAULT_ARGS,
    description="Train, evaluate on held-out data, and register qualifying models",
    schedule="0 4 * * *",
    start_date=datetime(2025, 1, 1),
    catchup=False,
    tags=["mlops", "training"],
    max_active_runs=1,
) as dag:
    load_task = PythonOperator(task_id="load_data", python_callable=load_data)
    train_task = PythonOperator(
        task_id="train_and_evaluate", python_callable=train_and_evaluate
    )
    decide_task = BranchPythonOperator(
        task_id="decide_promotion", python_callable=decide_promotion
    )
    register_task = PythonOperator(
        task_id="register_model", python_callable=register_model
    )
    skip_task = PythonOperator(
        task_id="skip_registration", python_callable=skip_registration
    )

    load_task >> train_task >> decide_task >> [register_task, skip_task]
