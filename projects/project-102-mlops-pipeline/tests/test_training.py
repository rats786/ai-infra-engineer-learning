"""Tests for the Project 102 training pipeline."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import numpy as np
import mlflow
import mlflow.sklearn
import pandas as pd

from src.data.preprocessing import DataPreprocessor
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
        preprocessor = DataPreprocessor()
        preprocessor.fit_transform(sample_split().drop(columns="target"))
        preprocessor.save_artifacts(self.preprocessing_dir)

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
        with self.assertRaises(FileNotFoundError):
            log_training_run(
                self.trainer, {"a": 1.0},
                preprocessing_dir=self.base_path / "missing", tracking_uri=self.tracking_uri,
            )


if __name__ == "__main__":
    unittest.main()


class EvaluationTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        base = Path(self.temp_directory.name)
        self.paths = {}
        for name, rows in (("train", 80), ("validation", 40), ("test", 40)):
            self.paths[name] = base / f"{name}.csv"
            sample_split(rows).to_csv(self.paths[name], index=False)
        self.trainer = ModelTrainer({"model_type": "logistic_regression"})
        self.trainer.train_from_path(self.paths["train"])

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_metrics_are_computed_from_real_predictions(self) -> None:
        from src.training.evaluate import compute_metrics

        metrics = compute_metrics([0, 1, 1, 0], [0, 1, 0, 0], "test_")
        self.assertAlmostEqual(metrics["test_accuracy"], 0.75)
        with self.assertRaises(ValueError):
            compute_metrics([], [])

    def test_evaluate_model_reports_both_splits(self) -> None:
        from src.training.evaluate import evaluate_model

        result = evaluate_model(
            self.trainer, self.paths["validation"], self.paths["test"]
        )
        self.assertIn("val_accuracy", result["metrics"])
        self.assertIn("test_f1", result["metrics"])
        self.assertEqual(sum(map(sum, result["confusion_matrix"]["test"])), 40)

    def test_evaluation_requires_trained_model(self) -> None:
        from src.training.evaluate import evaluate_model

        with self.assertRaises(RuntimeError):
            evaluate_model(
                ModelTrainer(), self.paths["validation"], self.paths["test"]
            )


class RegistryTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        base = Path(self.temp_directory.name)
        self.uri = f"sqlite:///{base / 'mlflow.db'}"
        sample_split().to_csv(base / "train.csv", index=False)
        trainer = ModelTrainer({"model_type": "logistic_regression"})
        trainer.train_from_path(base / "train.csv")
        self.run_ids = [
            log_training_run(
                trainer,
                {"test_accuracy": 0.9},
                tracking_uri=self.uri,
                experiment_name="registry-test",
            )["run_id"]
            for _ in range(3)
        ]

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_below_threshold_is_not_registered(self) -> None:
        from src.training.register import register_and_promote

        result = register_and_promote(
            self.run_ids[0], 0.5, tracking_uri=self.uri, model_name="m", threshold=0.8
        )
        self.assertFalse(result["registered"])
        self.assertEqual(len(mlflow.MlflowClient(self.uri).search_model_versions("name='m'")), 0)

    def test_promotion_only_replaces_production_with_equal_or_better(self) -> None:
        from src.training.register import register_and_promote

        kwargs = {"tracking_uri": self.uri, "model_name": "m", "threshold": 0.8}
        first = register_and_promote(self.run_ids[0], 0.9, **kwargs)
        worse = register_and_promote(self.run_ids[1], 0.85, **kwargs)
        better = register_and_promote(self.run_ids[2], 0.95, **kwargs)
        self.assertEqual(first["alias"], "production")
        self.assertEqual(worse["alias"], "staging")
        self.assertEqual(better["alias"], "production")
        client = mlflow.MlflowClient(self.uri)
        self.assertEqual(
            str(client.get_model_version_by_alias("m", "production").version), "3"
        )


class TrainingDagHandoffTestCase(unittest.TestCase):
    def test_find_latest_splits_picks_newest_complete_directory(self) -> None:
        from dags.training_pipeline import find_latest_splits

        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            for day, files in (
                ("2026-01-01", ("train", "validation", "test")),
                ("2026-01-02", ("train",)),
            ):
                (base / day).mkdir()
                for name in files:
                    (base / day / f"{name}.csv").write_text("a,target\n1,0\n")
                if day == "2026-01-01":
                    artifacts = base / day / "preprocessing"
                    artifacts.mkdir()
                    for name in ("preprocessing_pipeline.joblib", "feature_names.json",
                                 "preprocessing_config.json"):
                        (artifacts / name).write_text("fixture")
            self.assertTrue(
                find_latest_splits(directory)["train_path"].endswith("2026-01-01/train.csv")
            )
            with self.assertRaises(FileNotFoundError):
                find_latest_splits(str(base / "missing"))

    def test_incomplete_preprocessing_is_not_selected(self) -> None:
        from dags.training_pipeline import find_latest_splits

        with tempfile.TemporaryDirectory() as directory:
            split = Path(directory) / "2026-01-01"
            split.mkdir()
            for name in ("train", "validation", "test"):
                (split / f"{name}.csv").touch()
            with self.assertRaises(FileNotFoundError):
                find_latest_splits(directory)
