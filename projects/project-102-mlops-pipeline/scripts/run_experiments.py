"""Run several model configurations against the latest Sprint 2 splits and compare them.

Run inside the Airflow scheduler container (stdin keeps `scripts/` unmounted-safe):
    docker compose exec -T airflow-scheduler python - < scripts/run_experiments.py
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, "/opt/airflow")

import mlflow  # noqa: E402

from dags.training_pipeline import find_latest_splits  # noqa: E402
from src.training.evaluate import evaluate_model  # noqa: E402
from src.training.register import register_and_promote  # noqa: E402
from src.training.tracking import log_training_run  # noqa: E402
from src.training.train import ModelTrainer  # noqa: E402

CONFIGS = [
    ("logreg_c1", "logistic_regression", {"C": 1.0, "max_iter": 500}),
    ("logreg_c0.1", "logistic_regression", {"C": 0.1, "max_iter": 500}),
    ("rf_depth3", "random_forest", {"n_estimators": 50, "max_depth": 3}),
    ("gb_default", "gradient_boosting", {"n_estimators": 50, "max_depth": 2}),
]

splits = find_latest_splits("/opt/airflow/data/processed")
experiment = "project-102-experiment-comparison"
runs = []
for name, model_type, params in CONFIGS:
    trainer = ModelTrainer({"model_type": model_type, "hyperparameters": params})
    trainer.train_from_path(splits["train_path"])
    evaluation = evaluate_model(trainer, splits["validation_path"], splits["test_path"])
    run = log_training_run(
        trainer,
        evaluation["metrics"],
        preprocessing_dir=Path(splits["train_path"]).parent / "preprocessing",
        experiment_name=experiment,
        run_name=name,
    )
    runs.append((name, run["run_id"], evaluation["metrics"]))

client = mlflow.MlflowClient(os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000"))
found = client.search_runs(
    [client.get_experiment_by_name(experiment).experiment_id],
    order_by=["metrics.val_accuracy DESC"],
)
assert len(found) >= len(CONFIGS), "MLflow is missing runs"
print("RANKED_BY_VAL_ACCURACY")
for run in found[: len(CONFIGS)]:
    m = run.data.metrics
    print(f"{run.info.run_name:12s} val_acc={m['val_accuracy']:.3f} test_acc={m['test_accuracy']:.3f}")

# Select by validation accuracy, then apply the promotion rule on held-out test accuracy.
best = found[0]
result = register_and_promote(
    best.info.run_id,
    best.data.metrics["test_accuracy"],
    threshold=float(os.getenv("MODEL_PROMOTION_THRESHOLD", "0.85")),
)
print("REGISTRY_RESULT", result)
if result["registered"]:
    loaded = mlflow.sklearn.load_model(f"models:/{result['model_name']}@{result['alias']}")
    print("REGISTRY_MODEL_LOADS", type(loaded).__name__)
print("EXPERIMENTS_OK")
