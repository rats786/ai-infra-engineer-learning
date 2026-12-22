"""MLflow Model Registry registration and threshold-based promotion."""

from __future__ import annotations

import os
from typing import Any

import mlflow
from mlflow.tracking import MlflowClient

DEFAULT_MODEL_NAME = "mlops-classifier"
DEFAULT_THRESHOLD = 0.85
PRODUCTION_ALIAS = "production"
CANDIDATE_ALIAS = "staging"


def meets_threshold(metric_value: float, threshold: float) -> bool:
    return float(metric_value) >= float(threshold)


def register_and_promote(
    run_id: str,
    test_metric: float,
    tracking_uri: str | None = None,
    model_name: str | None = None,
    threshold: float | None = None,
    metric_name: str = "test_accuracy",
) -> dict[str, Any]:
    """Register a run's model only if it meets the threshold, then assign an alias.

    A qualifying model becomes `production` when no production model exists or when it
    scores at least as well as the current one; otherwise it stays `staging`.
    """
    name = model_name or os.getenv("MODEL_NAME", DEFAULT_MODEL_NAME)
    limit = (
        float(threshold)
        if threshold is not None
        else float(os.getenv("MODEL_PROMOTION_THRESHOLD", DEFAULT_THRESHOLD))
    )
    if not meets_threshold(test_metric, limit):
        return {
            "registered": False,
            "reason": f"{metric_name} {test_metric:.4f} is below threshold {limit:.4f}",
            "model_name": name,
            "run_id": run_id,
        }

    mlflow.set_tracking_uri(
        tracking_uri or os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
    )
    client = MlflowClient()
    version = mlflow.register_model(f"runs:/{run_id}/model", name).version
    client.set_model_version_tag(name, version, metric_name, f"{float(test_metric):.6f}")
    client.set_model_version_tag(name, version, "promotion_threshold", str(limit))

    alias = CANDIDATE_ALIAS
    previous_version = None
    try:
        current = client.get_model_version_by_alias(name, PRODUCTION_ALIAS)
        previous_version = current.version
        current_metric = client.get_model_version(name, current.version).tags.get(
            metric_name
        )
        if current_metric is None or float(test_metric) >= float(current_metric):
            alias = PRODUCTION_ALIAS
    except mlflow.exceptions.MlflowException:
        alias = PRODUCTION_ALIAS
    client.set_registered_model_alias(name, alias, version)

    return {
        "registered": True,
        "model_name": name,
        "version": str(version),
        "alias": alias,
        "previous_production_version": previous_version,
        "run_id": run_id,
        "threshold": limit,
    }
