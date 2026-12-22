"""Train on the latest processed split and verify the run through the MLflow server and MinIO.

Run inside the Airflow image from the project directory, piping the script through stdin
because ``scripts/`` is not mounted:
    docker compose exec -T -e MINIO_ROOT_USER -e MINIO_ROOT_PASSWORD \\
        airflow-scheduler python - < scripts/verify_mlflow.py
"""

from __future__ import annotations

import os
from pathlib import Path

import boto3
import mlflow
from sklearn.metrics import accuracy_score

from src.training.train import ModelTrainer, load_split
from src.training.tracking import log_training_run


def latest_split_dir(processed_dir: Path) -> Path:
    candidates = sorted(path.parent for path in processed_dir.glob("*/train.csv"))
    if not candidates:
        raise SystemExit(f"No processed splits found under {processed_dir}.")
    return candidates[-1]


def main() -> None:
    processed_dir = Path(os.getenv("PROCESSED_DATA_DIR", "/opt/airflow/data/processed"))
    models_dir = Path(os.getenv("MODELS_DIR", "/opt/airflow/models"))
    split_dir = latest_split_dir(processed_dir)

    trainer = ModelTrainer({"model_type": "logistic_regression", "random_seed": 42})
    trainer.train_from_path(split_dir / "train.csv")
    features, target = load_split(split_dir / "validation.csv")
    metrics = {"validation_accuracy": accuracy_score(target, trainer.predict(features))}

    result = log_training_run(
        trainer,
        metrics,
        preprocessing_dir=models_dir / "preprocessing",
        run_name="verify-mlflow",
        tags={"purpose": "verification"},
    )

    run = mlflow.tracking.MlflowClient().get_run(result["run_id"])
    assert run.data.params["model_type"] == "logistic_regression", "params missing"
    assert "validation_accuracy" in run.data.metrics, "metrics missing"

    bucket = os.getenv("MINIO_BUCKET", "mlflow-artifacts")
    s3 = boto3.client(
        "s3",
        endpoint_url=os.getenv("VERIFY_S3_ENDPOINT", "http://minio:9000"),
        aws_access_key_id=os.environ["MINIO_ROOT_USER"],
        aws_secret_access_key=os.environ["MINIO_ROOT_PASSWORD"],
    )
    keys = [
        item["Key"]
        for item in s3.list_objects_v2(Bucket=bucket).get("Contents", [])
        if result["run_id"] in item["Key"]
    ]
    assert keys, "No artifacts for the run were found in MinIO."

    print(f"run_id={result['run_id']}")
    print(f"metrics={run.data.metrics}")
    print(f"minio_objects={len(keys)}")
    print("MLFLOW_VERIFY_OK")


if __name__ == "__main__":
    main()
