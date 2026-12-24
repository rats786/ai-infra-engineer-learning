# Project 102 Sprint Tracker

**Target Project:** `project-102-mlops-pipeline`  
**Sprint Length:** 1 learning day per sprint  
**Learning Goal:** Understand each MLOps stage while implementing it  
**Final Scope:** Working local pipeline plus a declarative Kubernetes deployment  
**Execution Policy:** Local deployment and tests use Docker Compose; Kubernetes deployment and tests use Make targets. Every execution step requires prior user review and explicit approval.  
**Parent Task Board:** [TRACKER.md](TRACKER.md)  
**Status Legend:** `PLANNED` | `IN PROGRESS` | `BLOCKED` | `COMPLETE`

---

## Sprint Overview

| Sprint | Theme | Primary Outcome | Status |
| :--- | :--- | :--- | :--- |
| **Sprint 1** | Environment & infrastructure | Postgres, Redis, MinIO, and its bucket initializer are verified healthy | `COMPLETE` |
| **Sprint 2** | Airflow initialization & data pipeline | Airflow starts and real data flows through ingestion, validation, and preprocessing | `COMPLETE` |
| **Sprint 3** | Training & experiment tracking | Scikit-learn model trains, evaluates, and logs to MLflow | `COMPLETE` |
| **Sprint 4** | Local serving & observability | FastAPI serves predictions and Prometheus/Grafana observe it | `COMPLETE` |
| **Sprint 5** | End-to-end & Kubernetes | Automated lifecycle passes locally and deploys declaratively to Kubernetes | `PLANNED` |

---

## Sprint 1 — Environment & Infrastructure

**Mapped tasks:** TRK-01, TRK-02, TRK-03, TRK-04  
**Goal:** Understand Docker Compose, service dependencies, persisted data, secrets, and health checks.

### Plan

- [x] **S1-01: Prepare a secure local environment**
  - Create the ignored `.env` from `.env.example`.
  - Generate valid Airflow Fernet and webserver secret keys.
  - Validate Docker Compose configuration.
  - Review and approve every execution command before it runs; no secrets enter Git.
  - Covers the pending portion of **TRK-01**. Directory and dependency preparation from TRK-02/03/04 is already complete.
  - **Evidence:** `.env` created locally with generated secrets, placeholders verified removed, `.env` confirmed Git-ignored, and `docker compose config --quiet` passed on 29 November 2026.
- [x] **S1-02: Bring the Tier 1 data platform online**
  - Present the exact Docker Compose startup command and its expected ports, containers, and volumes for approval.
  - Start only PostgreSQL, Redis, MinIO, and the MinIO bucket initializer.
  - Keep Airflow, MLflow, monitoring, and Kubernetes out of this sprint.
  - **Evidence:** PostgreSQL and Redis report healthy on ports 5432 and 6379. MinIO is running on ports 9000/9001 using maintained Chainguard images. `minio-create-bucket` exited 0 and reported `mlflow-artifacts` created on 30 November 2026.
- [x] **S1-03: Prove the platform is healthy and preserve evidence**
  - Review the health-check commands, then verify PostgreSQL databases/users, Redis connectivity, MinIO health, and the `mlflow-artifacts` bucket.
  - Confirm expected ports, named volumes, and host resource impact.
  - Record evidence in this tracker and preserve named volumes and unrelated resources.
  - **Evidence:** `scripts/verify_tier1.py` passed service state, PostgreSQL, Redis, MinIO bucket, published-port, and persistent-volume checks on 30 November 2026.
  - **Operational note:** Tier 1 services remain running for continued learning. They can be stopped with `python scripts/verify_tier1.py --stop-after-validation` after a separately approved execution.

### Acceptance Criteria

- [x] `.env` is local, ignored, and contains no placeholders.
- [x] `docker compose config` succeeds.
- [x] Postgres, Redis, and MinIO are running and usable.
- [x] `mlflow-artifacts` exists in MinIO.
- [x] Each execution command was explicitly approved before it ran.
- [x] Local deployment/testing used Docker Compose; no Kubernetes cluster was contacted during Sprint 1.

### Learning Checkpoint

Explain in your own words:

1. Why PostgreSQL stores metadata while MinIO stores artifacts.
2. Why a health check is different from a container being “running.”
3. Why `.env` must not be committed.
4. Which services form Tier 1 and why they should start before Airflow.

---

## Sprint 2 — Data Pipeline

**Mapped tasks:** TRK-05, TRK-06, TRK-09, TRK-14  
**Goal:** Build and understand the path from raw data to validated train/validation/test datasets.

### Plan

- [x] **S2-01: Bring Airflow online**
  - Initialize the Airflow metadata database and admin user after user approval.
  - Start and verify the Airflow webserver and scheduler through Docker Compose.
  - Confirm the project DAGs load without import errors and record the approval/evidence trail.
  - **Evidence:** Airflow metadata initialization completed and the `airflow` Admin user was created. The webserver and scheduler became healthy, HTTP `/health` returned 200, all three project DAGs were listed, and `airflow dags list-import-errors` returned no data on 3 December 2026.
  - **Re-validation (21 December 2026, GitHub Codespace):** Repeated from a clean `.env` with user-approved commands. Airflow init created the Admin user, `/health` returned 200 with a healthy metadatabase and scheduler, all three DAGs were listed, and there were no import errors. Codespace-only fixes: installed `docker-compose-v2` and ran `chown -R 50000:0 logs data models`, because root-owned bind mounts blocked the Airflow user. The stack and its volumes were then removed.
- [x] **S2-02: Build the real data processing path**
  - Implement CSV ingestion, schema/missing/range validation, preprocessing, and train/validation/test splitting.
  - Persist raw and processed datasets plus reusable preprocessing artifacts.
  - Replace dummy inline DAG logic with calls into `src/data/` (**TRK-05, TRK-06, TRK-09**).
  - **Evidence:** Implemented CSV ingestion, schema/completeness/range validation, leakage-safe preprocessing, a committed sample CSV, and `src/data/` DAG wiring. Five focused tests passed inside the Airflow scheduler container, and `airflow dags list-import-errors` returned no errors on 3 December 2026.
  - **Re-validation (21 December 2026, GitHub Codespace):** `airflow dags list-import-errors` returned no data, and `tests/test_data.py` passed 5/5 in a one-off Airflow-image container. The Codespace proxy CA was mounted read-only and `PIP_CERT` set so pytest could be installed with TLS verification on. The run used `--no-deps`, and its network and volume were removed afterwards.
- [x] **S2-03: Prove the data pipeline is reproducible**
  - Replace skipped data tests with focused ingestion, validation, and preprocessing coverage (**TRK-14**).
  - Run one approved end-to-end data DAG and inspect task logs, outputs, and small XCom metadata.
  - Confirm invalid input fails clearly and valid input produces deterministic train/validation/test artifacts.
  - **Evidence (21 December 2026, GitHub Codespace):** The first end-to-end `airflow dags test data_pipeline` run exposed a defect: the DAG read `metadata["file_path"]`, but ingestion returns `output_path`, so `validate_data_quality` raised a KeyError and retried. After fixing both references in `dags/data_pipeline.py`, all three tasks succeeded. Two runs produced byte-identical train/validation/test CSVs and preprocessing artifacts (the validation report differs only by timestamp). XCom held only small ingestion metadata. A bad CSV (age 250, negative income, target 2) failed `validate_data_quality` with a `DataValidationError` and a range report, and preprocessing did not run. The stack and volumes were removed.

### Acceptance Criteria

- [x] Airflow database initialization completes successfully.
- [x] Airflow webserver and scheduler start without a dependency-resolution error.
- [x] The source CSV is saved under `data/raw/`.
- [x] Invalid data fails the validation task with an actionable error.
- [x] Processed train/validation/test files are created reproducibly.
- [x] The data DAG completes using the implemented modules.
- [x] Data tests pass.

### Learning Checkpoint

Be able to identify:

1. Where leakage can occur between training and test data.
2. Why preprocessing must be fitted only on training data.
3. Why XCom is appropriate for small metadata but not full datasets.
4. Where raw versus processed files belong.
5. Why one Airflow image can support the webserver, scheduler, and init process.

---

## Sprint 3 — Training & Experiment Tracking

**Mapped tasks:** TRK-07, TRK-08, TRK-10, TRK-15  
**Goal:** Train a real scikit-learn model and understand how MLflow records and selects model versions.

### Plan

- [x] **S3-01 / TRK-07:** Implement a deterministic scikit-learn trainer.
  - **Evidence (21 December 2026):** Replaced the `src/training/train.py` scaffold with a seeded `ModelTrainer` (logistic regression, random forest, gradient boosting) that trains from `train.csv` and saves and loads with joblib. The configured seed overrides any hyperparameter `random_state`. Seven `unittest` tests in `tests/test_training.py` passed in a one-off Airflow-image container, including determinism across all three model types. MLflow logging (S3-02) and evaluator tests (S3-03/S3-06) are still pending.
- [x] **S3-02 / TRK-07:** Log parameters, metrics, model artifacts, and preprocessing artifacts to MLflow.
  - **Evidence (22 December 2026):** Added `src/training/tracking.py` (`log_training_run`), which logs parameters, metrics, tags, the model, and preprocessing artifacts, with hermetic tests (unit suite 9/9). Live check in a GitHub Codespace: the MLflow server now builds from `Dockerfile.mlflow` (`v3.1.4` plus `psycopg2-binary` and `boto3`) to match the pinned `mlflow==3.1.4` client, and proxies artifacts to MinIO with `--serve-artifacts`, so clients need no S3 credentials. `scripts/verify_mlflow.py` trained on the Sprint 2 splits and logged a run (validation accuracy 0.75). Params and metrics were read back from the server, and the run's artifacts were present in the `mlflow-artifacts` bucket. The stack and volumes were removed afterwards.
- [x] **S3-03 / TRK-08:** Evaluate validation and test data without simulated metrics.
  - **Evidence (22 December 2026):** Replaced the evaluator scaffold with `src/training/evaluate.py`: accuracy, weighted precision/recall/F1 and confusion matrices on the validation and held-out test splits, computed only from real predictions (no simulated metrics). 3 unit tests added.
- [x] **S3-04 / TRK-08:** Implement the promotion threshold and registry registration rules.
  - **Evidence (22 December 2026):** Added `src/training/register.py`. A run is registered only if test accuracy meets `MODEL_PROMOTION_THRESHOLD` (default 0.85); a qualifying model takes the `production` alias if none exists or it scores at least as well as the current one, otherwise `staging` (aliases, since MLflow 3 deprecates stages). 2 unit tests cover rejection and promotion order.
- [x] **S3-05 / TRK-10:** Wire the training DAG to the implemented training/evaluation modules.
  - **Evidence (22 December 2026):** Rewrote `dags/training_pipeline.py` as load_data -> train_and_evaluate -> decide_promotion -> register_model | skip_registration, reading the newest Sprint 2 splits. The old deployment trigger was removed and returns with Sprint 5. `airflow dags test training_pipeline` succeeded end to end on the stack: the run was registered as version 1 of `mlops-classifier` with the `production` alias.
- [x] **S3-06 / TRK-15:** Replace skipped training tests with deterministic unit tests.
  - **Evidence (22 December 2026):** `tests/test_training.py` now has 15 passing `unittest` tests (trainer, MLflow tracking, evaluation, registry promotion, DAG split discovery), run in a one-off Airflow-image container.
- [x] **S3-07:** Run multiple experiment configurations and compare them in MLflow.
  - **Evidence (22 December 2026):** `scripts/run_experiments.py` ran four configurations (two logistic regressions, a random forest, gradient boosting) and ranked them from MLflow by validation accuracy. Gradient boosting scored 1.0 on both validation and test and became version 2 with the `production` alias, replacing version 1. It loaded from `models:/mlops-classifier@production`. The dataset is tiny (about 20 rows, with 4 rows each for validation and test), so these scores show the mechanics, not real model quality.

### Acceptance Criteria

- [x] A model trains from Sprint 2's processed data.
- [x] MLflow contains real parameters, metrics, and artifacts.
- [x] Test metrics are calculated from the held-out dataset.
- [x] A qualifying model is registered and promoted according to the threshold.
- [x] Training and evaluation tests pass.

### Learning Checkpoint

Explain:

1. The difference between an MLflow experiment, run, artifact, and registered model.
2. Why promotion should depend on held-out evaluation rather than training accuracy.
3. What information is in PostgreSQL versus MinIO.
4. How reproducibility is supported by fixed data and configuration.

---

## Sprint 4 — Local Serving & Observability

**Mapped tasks:** TRK-11, TRK-12, TRK-13, TRK-16, TRK-18  
**Goal:** Serve the registered model through an independent FastAPI service and observe its health and usage.

### Plan

- **Evidence (23 December 2026):** The data and training DAG tests completed
  against local PostgreSQL, MinIO, and MLflow. The registered
  `mlops-classifier@production` version 1 and its matching preprocessing
  artifacts loaded in the dedicated serving image. `/health` returned ready,
  a valid prediction returned 200, and invalid input returned 422. Serving
  tests passed 3/3, data tests 6/6, and training tests 16/16.
- The shared observability stack scraped `model-server:8000` successfully
  (`up=1`); Prometheus contained prediction counts and latency samples.
  Grafana's provisioned dashboard rendered scrape status, request-rate, and
  latency panels. At the time, the shared services mounted Project 102
  configuration from this worktree. The shared-discovery replacement has not
  yet been validated end to end. The full local stack and Kubernetes remain
  Sprint 5 work.
- [x] **S4-01 / TRK-11:** Implement FastAPI `/health`, `/predict`, and `/metrics` endpoints.
- [x] **S4-02 / TRK-11:** Load the selected MLflow model and matching preprocessing artifact.
- [x] **S4-03 / TRK-12:** Create `Dockerfile.model-server` and add the service to Docker Compose.
- [x] **S4-04 / TRK-13:** Add the model server as a static scrape target in Project 102's Prometheus configuration.
- [x] **S4-05 / TRK-16:** Add and run API tests for health, valid prediction, and invalid input.
- [x] **S4-06 / TRK-18:** Verify Prometheus receives request/latency metrics and Grafana displays them.

### Acceptance Criteria

- [x] The model server uses serving-specific dependencies, not the Airflow image.
- [x] `/health` and `/predict` return documented responses.
- [x] Input schema errors return a clear `4xx` response.
- [x] Prometheus successfully scrapes `/metrics`.
- [x] Grafana displays model-server request and latency metrics.
- [x] Serving tests pass.

### Learning Checkpoint

Explain:

1. Why Airflow's webserver cannot be used as the prediction API.
2. Why training and inference must use the same preprocessing steps.
3. The difference between service health and model readiness.
4. Which metrics help detect infrastructure problems versus model-quality problems.

---

## Sprint 5 — End-to-End & Kubernetes

**Mapped tasks:** TRK-17 plus Kubernetes deployment, verification, and rollback  
**Goal:** Complete the local lifecycle, then deploy through checked-in Kubernetes configuration.

### Plan

- [ ] **S5-01 / TRK-17:** Run the complete local Compose stack in tiers and verify every required endpoint.
- [ ] **S5-02:** Implement the deployment DAG against real registry, image, and health-check operations.
- [ ] **S5-03:** Update Kubernetes Deployment, Service, probes, resources, image tag, and ConfigMap declaratively.
- [ ] **S5-04:** Add `kustomization.yaml` if the final environment requires overlays.
- [ ] **S5-05:** Implement Make targets for manifest validation, deployment, status, testing, and deletion.
- [ ] **S5-06:** Present the exact Make targets and expected cluster side effects for review and approval.
- [ ] **S5-07:** After explicit approval, use Make targets to deploy, verify rollout, and test health, prediction, and metrics.
- [ ] **S5-08:** Test a declarative rollback through an approved Make target.
- [ ] **S5-09:** Run the end-to-end review from data ingestion to a Kubernetes-hosted prediction.

### Acceptance Criteria

- [ ] The complete local pipeline succeeds without placeholders.
- [ ] The data, training, and deployment DAGs are connected to real modules.
- [ ] Kubernetes manifests are the source of truth and pass validation.
- [ ] Deployment uses an immutable image tag.
- [ ] Liveness/readiness probes and rollback are demonstrated.
- [ ] A prediction is returned from the Kubernetes deployment.
- [ ] No imperative cluster edits are used.
- [ ] Kubernetes deployment and testing are executed through Make targets.

### Learning Checkpoint

Explain:

1. The difference between deploying a model artifact and deploying a serving image.
2. Why readiness and liveness probes serve different purposes.
3. How MLflow promotion triggers deployment.
4. How rollback restores the previous image and what it does not roll back automatically.

---

## Daily Review Format

At the end of each sprint, record:

1. What was built.
2. Which tests and validations passed.
3. What was learned.
4. What blocked progress.
5. The exact first task for the next sprint.

---

## Definition of Done

A sprint is complete only when:

- Its acceptance criteria are checked.
- Relevant focused tests pass.
- Configuration changes are committed and reviewed.
- The tracker is updated with evidence.
- Generated secrets remain outside Git.
- Kubernetes changes remain declarative.
