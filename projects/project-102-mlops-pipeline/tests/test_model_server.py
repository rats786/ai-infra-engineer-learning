"""Model serving API and registry handoff tests."""

import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import mlflow
import pandas as pd
from fastapi.testclient import TestClient

from src.data.preprocessing import DataPreprocessor
from src.deployment.server import app, load_registered_model
from src.training.tracking import log_training_run
from src.training.train import ModelTrainer


def training_data():
    return pd.DataFrame({
        "age": [20, 30, 40, 50, 60, 70],
        "annual_income": [20000, 30000, 40000, 50000, 60000, 70000],
        "account_tenure_months": [1, 2, 3, 4, 5, 6],
        "region": ["north", "south"] * 3,
    })


class ModelServerTestCase(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.uri = f"sqlite:///{Path(self.directory.name) / 'mlflow.db'}"
        features = training_data()
        preprocessor = DataPreprocessor()
        transformed = preprocessor.fit_transform(features)
        trainer = ModelTrainer()
        trainer.train(transformed, pd.Series([0, 0, 0, 1, 1, 1]))
        artifacts = Path(self.directory.name) / "preprocessing"
        preprocessor.save_artifacts(artifacts)
        run = log_training_run(
            trainer, {"test_accuracy": 1.0}, preprocessing_dir=artifacts,
            tracking_uri=self.uri, experiment_name="server-test",
        )
        self.version = mlflow.register_model(run["model_uri"], "server-test-model")
        mlflow.MlflowClient(self.uri).set_registered_model_alias(
            "server-test-model", "production", self.version.version
        )

    def tearDown(self):
        self.directory.cleanup()

    def test_registered_model_and_its_preprocessing_serve_predictions(self):
        env = {
            "MLFLOW_TRACKING_URI": self.uri,
            "MODEL_NAME": "server-test-model",
            "MODEL_ALIAS": "production",
        }
        with patch.dict(os.environ, env), TestClient(app) as client:
            self.assertEqual(client.get("/health").status_code, 200)
            customer = training_data().iloc[0].to_dict()
            response = client.post("/predict", json=customer)
            self.assertEqual(response.status_code, 200)
            self.assertIn(response.json()["prediction"], [0, 1])
            self.assertEqual(response.json()["model_version"], str(self.version.version))
            self.assertEqual(client.post("/predict", json={"age": 200}).status_code, 422)
            metrics = client.get("/metrics")
            self.assertEqual(metrics.status_code, 200)
            self.assertIn('model_server_requests_total{method="POST",route="/predict",status="200"}',
                          metrics.text)
            self.assertIn("model_server_request_duration_seconds_bucket", metrics.text)

    def test_missing_model_is_unready(self):
        with patch("src.deployment.server.load_registered_model", side_effect=RuntimeError("missing")):
            with TestClient(app) as client:
                self.assertEqual(client.get("/health").status_code, 503)
                self.assertEqual(client.post(
                    "/predict", json=training_data().iloc[0].to_dict()
                ).status_code, 503)

    def test_missing_preprocessing_fails_closed(self):
        with patch.dict(os.environ, {
            "MLFLOW_TRACKING_URI": self.uri, "MODEL_NAME": "server-test-model",
            "MODEL_ALIAS": "production",
        }):
            with patch.object(mlflow.MlflowClient, "download_artifacts", side_effect=FileNotFoundError):
                with self.assertRaises(FileNotFoundError):
                    load_registered_model()
