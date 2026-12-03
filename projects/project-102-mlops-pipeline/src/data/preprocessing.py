"""Leakage-safe preprocessing for the Project 102 tabular pipeline."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler


class DataPreprocessor:
    """Fit transformations on training features and reuse them for inference."""

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}
        self.preprocessing_pipeline: ColumnTransformer | None = None
        self.feature_names: list[str] = []

    def create_pipeline(self, df: pd.DataFrame) -> ColumnTransformer:
        target_column = self.config.get("target_column")
        features = df.drop(columns=[target_column], errors="ignore") if target_column else df
        numerical = features.select_dtypes(include="number").columns.tolist()
        categorical = features.select_dtypes(
            include=["object", "string", "category", "bool"]
        ).columns.tolist()

        transformers = []
        if numerical:
            transformers.append(
                (
                    "numerical",
                    Pipeline(
                        [
                            ("imputer", SimpleImputer(strategy="median")),
                            ("scaler", StandardScaler()),
                        ]
                    ),
                    numerical,
                )
            )
        if categorical:
            transformers.append(
                (
                    "categorical",
                    Pipeline(
                        [
                            (
                                "imputer",
                                SimpleImputer(strategy="most_frequent"),
                            ),
                            (
                                "encoder",
                                OneHotEncoder(
                                    handle_unknown="ignore", sparse_output=False
                                ),
                            ),
                        ]
                    ),
                    categorical,
                )
            )

        if not transformers:
            raise ValueError("No preprocessable feature columns were found.")
        self.preprocessing_pipeline = ColumnTransformer(transformers)
        return self.preprocessing_pipeline

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.preprocessing_pipeline is None:
            self.create_pipeline(df)
        assert self.preprocessing_pipeline is not None
        transformed = self.preprocessing_pipeline.fit_transform(df)
        self.feature_names = self.preprocessing_pipeline.get_feature_names_out().tolist()
        return pd.DataFrame(
            transformed, columns=self.feature_names, index=df.index
        )

    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        if self.preprocessing_pipeline is None:
            raise RuntimeError("Preprocessing pipeline must be fitted before transform.")
        transformed = self.preprocessing_pipeline.transform(df)
        return pd.DataFrame(
            transformed, columns=self.feature_names, index=df.index
        )

    def save_artifacts(self, output_dir: str | Path) -> dict[str, str]:
        if self.preprocessing_pipeline is None:
            raise RuntimeError("Fit the preprocessing pipeline before saving artifacts.")

        destination = Path(output_dir)
        destination.mkdir(parents=True, exist_ok=True)
        pipeline_path = destination / "preprocessing_pipeline.joblib"
        feature_path = destination / "feature_names.json"
        config_path = destination / "preprocessing_config.json"

        joblib.dump(self.preprocessing_pipeline, pipeline_path)
        feature_path.write_text(json.dumps(self.feature_names), encoding="utf-8")
        config_path.write_text(json.dumps(self.config, indent=2), encoding="utf-8")
        return {
            "pipeline_path": str(pipeline_path),
            "feature_names_path": str(feature_path),
            "config_path": str(config_path),
        }

    @staticmethod
    def load_artifacts(artifacts_dir: str | Path) -> "DataPreprocessor":
        directory = Path(artifacts_dir)
        config_path = directory / "preprocessing_config.json"
        feature_path = directory / "feature_names.json"
        pipeline_path = directory / "preprocessing_pipeline.joblib"
        missing = [
            str(path)
            for path in (config_path, feature_path, pipeline_path)
            if not path.is_file()
        ]
        if missing:
            raise FileNotFoundError(f"Missing preprocessing artifacts: {missing}")

        preprocessor = DataPreprocessor(json.loads(config_path.read_text(encoding="utf-8")))
        preprocessor.feature_names = json.loads(
            feature_path.read_text(encoding="utf-8")
        )
        preprocessor.preprocessing_pipeline = joblib.load(pipeline_path)
        return preprocessor


def split_and_preprocess(
    input_path: str | Path,
    output_dir: str | Path,
    artifacts_dir: str | Path,
    target_column: str,
    test_size: float = 0.2,
    validation_size: float = 0.2,
    random_seed: int = 42,
) -> dict[str, Any]:
    """Split raw data, fit only on training data, and persist reproducible outputs."""
    if not 0 < test_size < 1 or not 0 < validation_size < 1:
        raise ValueError("test_size and validation_size must be between 0 and 1.")

    frame = pd.read_csv(input_path)
    if target_column not in frame.columns:
        raise ValueError(f"Target column '{target_column}' is missing.")
    if len(frame) < 5:
        raise ValueError("At least five rows are required for train/validation/test splits.")

    stratify = frame[target_column] if frame[target_column].nunique() > 1 else None
    train_frame, test_frame = train_test_split(
        frame,
        test_size=test_size,
        random_state=random_seed,
        stratify=stratify,
    )
    train_stratify = (
        train_frame[target_column] if train_frame[target_column].nunique() > 1 else None
    )
    train_frame, validation_frame = train_test_split(
        train_frame,
        test_size=validation_size,
        random_state=random_seed,
        stratify=train_stratify,
    )

    preprocessor = DataPreprocessor({"target_column": target_column})
    train_features = train_frame.drop(columns=[target_column])
    validation_features = validation_frame.drop(columns=[target_column])
    test_features = test_frame.drop(columns=[target_column])

    transformed_train = preprocessor.fit_transform(train_features)
    transformed_validation = preprocessor.transform(validation_features)
    transformed_test = preprocessor.transform(test_features)

    for transformed, original in (
        (transformed_train, train_frame),
        (transformed_validation, validation_frame),
        (transformed_test, test_frame),
    ):
        transformed[target_column] = original[target_column].to_numpy()

    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    paths = {
        "train_path": destination / "train.csv",
        "validation_path": destination / "validation.csv",
        "test_path": destination / "test.csv",
    }
    transformed_train.to_csv(paths["train_path"], index=False)
    transformed_validation.to_csv(paths["validation_path"], index=False)
    transformed_test.to_csv(paths["test_path"], index=False)
    artifacts = preprocessor.save_artifacts(artifacts_dir)

    return {
        "train_path": str(paths["train_path"]),
        "validation_path": str(paths["validation_path"]),
        "test_path": str(paths["test_path"]),
        "train_size": len(transformed_train),
        "validation_size": len(transformed_validation),
        "test_size": len(transformed_test),
        "feature_count": len(preprocessor.feature_names),
        **artifacts,
    }
