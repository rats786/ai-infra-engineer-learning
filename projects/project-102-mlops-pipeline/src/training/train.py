"""Deterministic scikit-learn training for the Project 102 tabular pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.base import BaseEstimator
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression

SUPPORTED_MODELS: dict[str, type[BaseEstimator]] = {
    "logistic_regression": LogisticRegression,
    "random_forest": RandomForestClassifier,
    "gradient_boosting": GradientBoostingClassifier,
}


def load_split(
    path: str | Path, target_column: str = "target"
) -> tuple[pd.DataFrame, pd.Series]:
    """Load a processed split and separate its features from the target."""
    frame = pd.read_csv(path)
    if target_column not in frame.columns:
        raise ValueError(f"Target column '{target_column}' is missing from {path}.")
    return frame.drop(columns=[target_column]), frame[target_column]


class ModelTrainer:
    """Train one classifier with a fixed seed so identical inputs give identical models."""

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}
        self.model_type: str = self.config.get("model_type", "logistic_regression")
        self.hyperparameters: dict[str, Any] = dict(
            self.config.get("hyperparameters", {})
        )
        self.random_seed: int = int(self.config.get("random_seed", 42))
        self.target_column: str = self.config.get("target_column", "target")
        self.model: BaseEstimator | None = None
        self.feature_names: list[str] = []

    def create_model(self) -> BaseEstimator:
        if self.model_type not in SUPPORTED_MODELS:
            supported = ", ".join(sorted(SUPPORTED_MODELS))
            raise ValueError(
                f"Unsupported model_type '{self.model_type}'. Supported: {supported}."
            )
        # The configured seed always wins so runs stay reproducible.
        params = {**self.hyperparameters, "random_state": self.random_seed}
        return SUPPORTED_MODELS[self.model_type](**params)

    def train(self, features: pd.DataFrame, target: pd.Series) -> BaseEstimator:
        if features.empty:
            raise ValueError("Training features are empty.")
        if len(features) != len(target):
            raise ValueError("Features and target must have the same number of rows.")
        if target.nunique() < 2:
            raise ValueError("Training target must contain at least two classes.")

        self.model = self.create_model()
        self.model.fit(features, target)
        self.feature_names = features.columns.tolist()
        return self.model

    def train_from_path(self, train_path: str | Path) -> dict[str, Any]:
        features, target = load_split(train_path, self.target_column)
        self.train(features, target)
        return {
            "model_type": self.model_type,
            "hyperparameters": self.model.get_params(),
            "random_seed": self.random_seed,
            "train_rows": len(features),
            "feature_count": len(self.feature_names),
        }

    def predict(self, features: pd.DataFrame) -> Any:
        if self.model is None:
            raise RuntimeError("Model has not been trained or loaded.")
        return self.model.predict(features[self.feature_names])

    def save_model(self, output_path: str | Path) -> str:
        if self.model is None:
            raise RuntimeError("Model has not been trained or loaded.")
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        joblib.dump(
            {
                "model": self.model,
                "feature_names": self.feature_names,
                "model_type": self.model_type,
                "random_seed": self.random_seed,
            },
            destination,
        )
        return str(destination)

    @staticmethod
    def load_model(model_path: str | Path) -> "ModelTrainer":
        payload = joblib.load(model_path)
        trainer = ModelTrainer(
            {"model_type": payload["model_type"], "random_seed": payload["random_seed"]}
        )
        trainer.model = payload["model"]
        trainer.feature_names = payload["feature_names"]
        return trainer
