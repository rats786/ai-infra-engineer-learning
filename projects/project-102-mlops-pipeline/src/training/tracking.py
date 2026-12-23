"""MLflow experiment tracking for Project 102 training runs."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Any

import mlflow
import mlflow.sklearn

from src.training.train import ModelTrainer

DEFAULT_EXPERIMENT = "project-102-customer-model"


def log_training_run(
    trainer: ModelTrainer,
    metrics: dict[str, float],
    preprocessing_dir: str | Path | None = None,
    tracking_uri: str | None = None,
    experiment_name: str | None = None,
    run_name: str | None = None,
    tags: dict[str, str] | None = None,
    extra_params: dict[str, Any] | None = None,
) -> dict[str, str]:
    """Record a trained model's parameters, metrics, model, and preprocessing artifacts."""
    if trainer.model is None:
        raise RuntimeError("Train the model before logging it to MLflow.")
    if not metrics:
        raise ValueError("At least one metric is required to log a run.")

    if preprocessing_dir is not None:
        missing = [
            name for name in (
                "preprocessing_pipeline.joblib",
                "feature_names.json",
                "preprocessing_config.json",
            )
            if not (Path(preprocessing_dir) / name).is_file()
        ]
        if missing:
            raise FileNotFoundError(f"Missing preprocessing artifacts: {missing}")

    mlflow.set_tracking_uri(
        tracking_uri or os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
    )
    mlflow.set_experiment(
        experiment_name or os.getenv("MLFLOW_EXPERIMENT_NAME", DEFAULT_EXPERIMENT)
    )

    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_param("model_type", trainer.model_type)
        mlflow.log_param("random_seed", trainer.random_seed)
        mlflow.log_param("feature_count", len(trainer.feature_names))
        mlflow.log_params(trainer.model.get_params())
        if extra_params:
            mlflow.log_params(extra_params)
        mlflow.log_metrics({name: float(value) for name, value in metrics.items()})
        if tags:
            mlflow.set_tags(tags)

        mlflow.sklearn.log_model(trainer.model, artifact_path="model")
        if preprocessing_dir is not None:
            mlflow.log_artifacts(str(preprocessing_dir), artifact_path="preprocessing")

        return {
            "run_id": run.info.run_id,
            "experiment_id": run.info.experiment_id,
            "model_uri": f"runs:/{run.info.run_id}/model",
        }
