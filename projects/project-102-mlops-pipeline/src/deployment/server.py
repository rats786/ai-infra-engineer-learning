"""Local inference API for the model selected in the MLflow registry."""

from contextlib import asynccontextmanager
import logging
import os
import tempfile
import time

import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI, HTTPException, Request, Response
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, Histogram, generate_latest
from pydantic import BaseModel, ConfigDict, Field

from src.data.preprocessing import DataPreprocessor

logger = logging.getLogger(__name__)
registry = CollectorRegistry()
requests_total = Counter(
    "model_server_requests_total", "HTTP requests", ("method", "route", "status"),
    registry=registry,
)
request_duration = Histogram(
    "model_server_request_duration_seconds", "HTTP request duration",
    ("method", "route"), registry=registry,
)


class Customer(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)

    age: int = Field(ge=18, le=100)
    annual_income: int = Field(ge=0, le=1_000_000)
    account_tenure_months: int = Field(ge=0, le=1200)
    region: str = Field(min_length=1, max_length=100)


def load_registered_model():
    uri = os.getenv("MLFLOW_TRACKING_URI", "http://mlflow:5000")
    name = os.getenv("MODEL_NAME", "mlops-classifier")
    alias = os.getenv("MODEL_ALIAS", "production")
    mlflow.set_tracking_uri(uri)
    client = mlflow.MlflowClient(tracking_uri=uri)
    version = client.get_model_version_by_alias(name, alias)
    if not version.run_id:
        raise ValueError("Registered model version has no source run.")
    model = mlflow.sklearn.load_model(f"models:/{name}/{version.version}")
    with tempfile.TemporaryDirectory() as directory:
        artifacts = client.download_artifacts(version.run_id, "preprocessing", directory)
        preprocessor = DataPreprocessor.load_artifacts(artifacts)
    expected = getattr(model, "feature_names_in_", None)
    if expected is not None and list(expected) != preprocessor.feature_names:
        raise ValueError("Model and preprocessing feature names do not match.")
    return model, preprocessor, str(version.version)


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.bundle = None
    try:
        app.state.bundle = load_registered_model()
    except Exception:
        logger.exception("Could not load the registered model and preprocessing artifacts")
    yield


app = FastAPI(title="Project 102 Model Server", lifespan=lifespan)


@app.middleware("http")
async def measure_requests(request: Request, call_next):
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        if request.url.path != "/metrics":
            route = request.scope.get("route")
            route_label = route.path if route is not None else "unmatched"
            method = request.method if request.method in {"GET", "POST"} else "OTHER"
            requests_total.labels(method, route_label, str(status)).inc()
            request_duration.labels(method, route_label).observe(time.perf_counter() - start)


@app.get("/health")
def health(request: Request):
    if request.app.state.bundle is None:
        raise HTTPException(status_code=503, detail="Model is not ready")
    return {"status": "ready", "model_version": request.app.state.bundle[2]}


@app.post("/predict")
def predict(customer: Customer, request: Request):
    bundle = request.app.state.bundle
    if bundle is None:
        raise HTTPException(status_code=503, detail="Model is not ready")
    model, preprocessor, version = bundle
    features = preprocessor.transform(pd.DataFrame([customer.model_dump()]))
    prediction = model.predict(features)[0]
    return {"prediction": int(prediction), "model_version": version}


@app.get("/metrics", include_in_schema=False)
def metrics():
    return Response(content=generate_latest(registry), headers={"Content-Type": CONTENT_TYPE_LATEST})
