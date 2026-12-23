# Project 02: End-to-End MLOps Pipeline

## Overview

Build a comprehensive MLOps pipeline that manages the complete ML lifecycle from data ingestion to model deployment with automated training, experiment tracking, and continuous deployment.

## Learning Objectives

- Build complete ML pipeline with data versioning (DVC)
- Implement experiment tracking with MLflow
- Create automated training workflows with Apache Airflow
- Implement model registry and versioning
- Build CI/CD pipeline for model deployment
- Monitor model performance in production

## Prerequisites

- Completed Project 01
- Completed Modules 01-06 (especially mod-105 and mod-106)
- Understanding of ML training workflows
- Familiarity with data pipelines

## Project Specifications

Based on [proj-102 from project-specifications.json](../../curriculum/project-specifications.json)

**Duration:** 40 hours

**Difficulty:** Medium-High

## Technologies

- **Data Versioning:** DVC
- **Experiment Tracking:** MLflow
- **Workflow Orchestration:** Apache Airflow
- **CI/CD:** GitHub Actions
- **Containerization:** Docker, Kubernetes
- **Monitoring:** Prometheus, Grafana

## Project Structure

```
project-102-mlops-pipeline/
├── README.md (this file)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .env.example
├── dags/                  # Airflow DAGs
│   ├── data_pipeline.py
│   ├── training_pipeline.py
│   └── deployment_pipeline.py
├── src/
│   ├── data/              # Data processing
│   ├── training/          # Model training
│   ├── deployment/        # Deployment scripts
│   └── monitoring/        # Monitoring scripts
├── tests/
│   ├── test_data.py
│   ├── test_training.py
│   └── test_deployment.py
├── data/                  # DVC tracked data
│   ├── .gitkeep
│   └── .dvc
├── models/                # DVC tracked models
├── mlflow/                # MLflow configuration
├── kubernetes/            # K8s manifests
├── docs/
│   ├── ARCHITECTURE.md
│   ├── PIPELINE.md
│   ├── MLFLOW.md
│   └── DEPLOYMENT.md
└── .github/workflows/
    └── mlops-ci-cd.yml
```

## Getting Started

### TODO: Complete Implementation

This project is currently a stub. Your task is to implement the complete MLOps pipeline following the specifications.

**Implementation Steps:**

1. **Setup Data Pipeline**
   - Implement data ingestion
   - Add DVC for data versioning
   - Create data validation checks

2. **Build Training Pipeline**
   - Implement training script with MLflow tracking
   - Create Airflow DAG for orchestration
   - Add hyperparameter tuning

3. **Setup Model Registry**
   - Configure MLflow Model Registry
   - Implement model versioning workflow
   - Add model validation gates

4. **Implement Deployment Pipeline**
   - Create automated deployment from registry
   - Deploy to Kubernetes (extending Project 01)
   - Add rollback capabilities

5. **Add Monitoring**
   - Track model performance metrics
   - Implement drift detection
   - Setup alerts

6. **CI/CD Integration**
   - Create GitHub Actions workflow
   - Automated testing
   - Automated deployment triggers

## Key Features to Implement

### 1. Data Pipeline (Airflow DAG)

```python
# TODO: Implement data_pipeline.py
# - Data ingestion task
# - Data validation task
# - Data preprocessing task
# - DVC commit task
```

### 2. Training Pipeline (Airflow DAG)

```python
# Implemented in dags/training_pipeline.py (Sprint 3):
# load_data -> train_and_evaluate (MLflow logging) -> decide_promotion
#   -> register_model | skip_registration
# - Reads the newest Sprint 2 train/validation/test splits
# - Evaluates on held-out data (src/training/evaluate.py)
# - Registers in the MLflow Model Registry only if test accuracy >= MODEL_PROMOTION_THRESHOLD
#   (src/training/register.py); the model gets the `production` alias if it
#   is at least as good as the current one, otherwise `staging`
# TODO (Sprint 5): trigger deployment after promotion
```

Compare model configurations with `scripts/run_experiments.py` (run inside the scheduler container).

### Local model serving and shared observability

The Sprint 4 model server exposes `GET /health`, `POST /predict`, and
`GET /metrics`. It loads the MLflow `mlops-classifier@production` version and
the preprocessing artifacts from that version's run. A missing model or
artifact leaves the server unready (`/health` and `/predict` return 503);
restart the model server after a qualifying model has been registered. Select
a different model or alias with `MODEL_NAME` and `MODEL_ALIAS`.

The data DAG publishes each split and its preprocessing artifacts together in
a unique directory. The training DAG ignores older splits without those
artifacts: rerun the data and training DAGs after upgrading, then restart the
model server. Existing registry versions without matching artifacts cannot be
served safely; register a new version.

The intended Prometheus and Grafana are from the
`rats786/observability` repository's `feat/observability-initial-setup`
branch. That stack and Project 102 must run on the **same Docker daemon**.
Its Compose network is normally `observability_default`; set
`OBSERVABILITY_NETWORK` if its actual name differs. With that stack already
running, include the optional overlay when starting Project 102:

```sh
docker compose -f docker-compose.yml -f compose.observability.yml up -d model-server
```

The overlay joins only `model-server` to the external network. Project 102's
old Prometheus and Grafana are behind the `legacy-monitoring` profile and must
not be started alongside the shared stack on ports 9090 and 3000.

The observability repository still needs this job in
`prometheus/prometheus-dev.yaml` and a model-server dashboard, followed by its
normal config validation and reload:

```yaml
  - job_name: project-102-model-server
    static_configs:
      - targets: ["model-server:8000"]
```

For example, send `POST /predict` JSON with `age`, `annual_income`,
`account_tenure_months`, and `region`; the response contains `prediction`
and `model_version`. Invalid input returns 422. Prometheus receives
`model_server_requests_total` and `model_server_request_duration_seconds`
histogram metrics, labeled by bounded HTTP method and route; request counters
also include status. `/metrics` scrapes are excluded from request metrics.
These indicate serving health, not model accuracy or drift.

### 3. Model Registry Workflow

```python
# TODO: Implement model registry logic
# - Staging → Production promotion
# - Model versioning
# - A/B testing support
```

### 4. Deployment Automation

```python
# TODO: Implement deployment automation
# - Automatic deployment on model promotion
# - Rolling update to Kubernetes
# - Rollback on failure
```

## Success Criteria

- [ ] Complete pipeline executes successfully end-to-end
- [ ] 5+ experiments tracked in MLflow with metrics
- [ ] Data versioned with DVC and retrievable
- [ ] Model deployed automatically when promoted to Production
- [ ] Pipeline execution time <30 minutes for sample dataset
- [ ] All tests passing with 75%+ coverage
- [ ] Documentation allowing reproduction of pipeline

## Architecture Diagram

```
Data Sources → Ingestion (Airflow) → Data Lake (S3 + DVC)
                                            ↓
                                       Processing
                                            ↓
                                       Training (MLflow)
                                            ↓
                                    Model Registry (MLflow)
                                            ↓
                            (Promote to Production trigger)
                                            ↓
                              CI/CD Pipeline (GitHub Actions)
                                            ↓
                            Kubernetes Deployment (from Project 01)
                                            ↓
                                      Monitoring
```

## Resources

- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [MLflow Documentation](https://mlflow.org/docs/latest/index.html)
- [DVC Documentation](https://dvc.org/doc)
- [MLOps Best Practices](https://cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning)

## Timeline

- **Week 1:** Data pipeline and DVC setup
- **Week 2:** Training pipeline and MLflow integration
- **Week 3:** Model registry and deployment automation
- **Week 4:** Monitoring, testing, and documentation

## Next Steps

1. ✅ Review project specifications in detail
2. ✅ Set up development environment
3. ✅ Start with data pipeline implementation
4. ✅ Proceed systematically through each component

---

**Note:** This is a learning project. Focus on understanding each component deeply rather than rushing through implementation.

**Questions?** Refer to [CURRICULUM.md](../../CURRICULUM.md) or open a GitHub Discussion.
