"""Tests for the Project 102 training pipeline."""

import tempfile
import unittest
from pathlib import Path

import numpy as np
import mlflow
import mlflow.sklearn
import pandas as pd

from src.training.train import ModelTrainer, load_split
from src.training.tracking import log_training_run


def sample_split(rows: int = 60) -> pd.DataFrame:
    generator = np.random.default_rng(0)
    first = generator.normal(size=rows)
    second = generator.normal(size=rows)
    return pd.DataFrame(
        {
            "numerical__first": first,
            "numerical__second": second,
            "target": (first + 0.5 * second > 0).astype(int),
        }
    )


class ModelTrainerTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_directory.name)
        self.train_path = self.base_path / "train.csv"
        sample_split().to_csv(self.train_path, index=False)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_load_split_rejects_missing_target(self) -> None:
        path = self.base_path / "no_target.csv"
        pd.DataFrame({"a": [1, 2]}).to_csv(path, index=False)
        with self.assertRaises(ValueError):
            load_split(path)

    def test_training_is_deterministic(self) -> None:
        features, target = load_split(self.train_path)
        for model_type in ("logistic_regression", "random_forest", "gradient_boosting"):
            first = ModelTrainer({"model_type": model_type, "random_seed": 7})
            second = ModelTrainer({"model_type": model_type, "random_seed": 7})
            first.train(features, target)
            second.train(features, target)
            np.testing.assert_array_equal(
                first.predict(features), second.predict(features)
            )

    def test_seed_overrides_hyperparameters(self) -> None:
        trainer = ModelTrainer(
            {
                "model_type": "random_forest",
                "random_seed": 1,
                "hyperparameters": {"random_state": 99, "n_estimators": 5},
            }
        )
        model = trainer.create_model()
        self.assertEqual(model.random_state, 1)
        self.assertEqual(model.n_estimators, 5)

    def test_unsupported_model_type_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            ModelTrainer({"model_type": "unknown"}).create_model()

    def test_single_class_target_is_rejected(self) -> None:
        features, target = load_split(self.train_path)
        with self.assertRaises(ValueError):
            ModelTrainer().train(features, pd.Series(0, index=target.index))

    def test_save_and_load_round_trip(self) -> None:
        trainer = ModelTrainer({"model_type": "logistic_regression"})
        summary = trainer.train_from_path(self.train_path)
        self.assertEqual(summary["train_rows"], 60)
        self.assertEqual(summary["feature_count"], 2)

        saved = trainer.save_model(self.base_path / "models" / "model.joblib")
        loaded = ModelTrainer.load_model(saved)
        features, _ = load_split(self.train_path)
        np.testing.assert_array_equal(
            trainer.predict(features), loaded.predict(features)
        )

    def test_predict_requires_trained_model(self) -> None:
        with self.assertRaises(RuntimeError):
            ModelTrainer().predict(pd.DataFrame({"a": [1]}))


class MlflowTrackingTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_directory.name)
        self.tracking_uri = (self.base_path / "mlruns").as_uri()
        features, target = sample_split().drop(columns="target"), sample_split()["target"]
        self.trainer = ModelTrainer({"model_type": "logistic_regression", "random_seed": 3})
        self.trainer.train(features, target)
        self.preprocessing_dir = self.base_path / "preprocessing"
        self.preprocessing_dir.mkdir()
        (self.preprocessing_dir / "feature_names.json").write_text("[]")

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_logs_params_metrics_and_artifacts(self) -> None:
        result = log_training_run(
            self.trainer,
            {"validation_accuracy": 0.9},
            preprocessing_dir=self.preprocessing_dir,
            tracking_uri=self.tracking_uri,
            experiment_name="unit-test",
            tags={"stage": "test"},
        )

        client = mlflow.tracking.MlflowClient(self.tracking_uri)
        run = client.get_run(result["run_id"])
        self.assertEqual(run.data.params["model_type"], "logistic_regression")
        self.assertEqual(run.data.params["random_seed"], "3")
        self.assertEqual(run.data.metrics["validation_accuracy"], 0.9)
        self.assertEqual(run.data.tags["stage"], "test")
        artifacts = {item.path for item in client.list_artifacts(result["run_id"])}
        self.assertIn("preprocessing", artifacts)
        self.assertEqual(result["model_uri"], f"runs:/{result['run_id']}/model")

        logged_model = mlflow.sklearn.load_model(result["model_uri"])
        features = sample_split().drop(columns="target")
        np.testing.assert_array_equal(
            logged_model.predict(features), self.trainer.predict(features)
        )

    def test_requires_trained_model_and_metrics(self) -> None:
        with self.assertRaises(RuntimeError):
            log_training_run(ModelTrainer(), {"a": 1.0}, tracking_uri=self.tracking_uri)
        with self.assertRaises(ValueError):
            log_training_run(self.trainer, {}, tracking_uri=self.tracking_uri)


if __name__ == "__main__":
    unittest.main()
