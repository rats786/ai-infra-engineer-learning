"""Held-out evaluation for Project 102 classifiers using real predictions only."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

from src.training.train import ModelTrainer, load_split


def compute_metrics(y_true: Any, y_pred: Any, prefix: str = "") -> dict[str, float]:
    """Compute accuracy, weighted precision/recall/F1 from true and predicted labels."""
    if len(y_true) == 0 or len(y_true) != len(y_pred):
        raise ValueError("Labels and predictions must be non-empty and equal length.")
    average = {"average": "weighted", "zero_division": 0}
    metrics = {
        "accuracy": accuracy_score(y_true, y_pred),
        "precision": precision_score(y_true, y_pred, **average),
        "recall": recall_score(y_true, y_pred, **average),
        "f1": f1_score(y_true, y_pred, **average),
    }
    return {f"{prefix}{name}": float(value) for name, value in metrics.items()}


def evaluate_split(
    trainer: ModelTrainer, path: str | Path, prefix: str
) -> dict[str, Any]:
    """Evaluate a trained model on one processed split."""
    features, target = load_split(path, trainer.target_column)
    predictions = trainer.predict(features)
    labels = sorted(set(target) | set(predictions))
    matrix = confusion_matrix(target, predictions, labels=labels)
    return {
        "metrics": compute_metrics(target, predictions, prefix),
        "confusion_matrix": matrix.tolist(),
        "labels": [int(label) for label in labels],
        "rows": int(len(target)),
    }


def evaluate_model(
    trainer: ModelTrainer, validation_path: str | Path, test_path: str | Path
) -> dict[str, Any]:
    """Evaluate on validation and held-out test data; metrics are prefixed per split."""
    validation = evaluate_split(trainer, validation_path, "val_")
    test = evaluate_split(trainer, test_path, "test_")
    return {
        "metrics": {**validation["metrics"], **test["metrics"]},
        "confusion_matrix": {
            "validation": validation["confusion_matrix"],
            "test": test["confusion_matrix"],
        },
        "rows": {"validation": validation["rows"], "test": test["rows"]},
    }
