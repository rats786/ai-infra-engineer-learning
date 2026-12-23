# Sprint 4 local-agent handoff

> Historical handoff: Sprint 4 was subsequently verified end to end on
> 23 December 2026. See [SPRINT_TRACKER.md](SPRINT_TRACKER.md) for current
> status and evidence. The Prometheus configuration and Grafana dashboard are
> now owned by Project 102; the observability repository has no changes.

## Goal and scope

Finish Sprint 4 for Project 102 using the locally deployed Prometheus and
Grafana from `rats786/observability`, branch
`feat/observability-initial-setup`. Do not start Project 102's legacy
Prometheus/Grafana services. The two Compose projects must use the same Docker
daemon so that the model server can join `observability_default`.

## Current Project 102 changes

The current worktree is on `feature/k8s-remediation-docs`, based on commit
`d11ada5`. Sprint 4 changes are uncommitted and must be reviewed before
committing:

- `src/deployment/server.py` implements `/health`, `/predict`, and `/metrics`.
  It loads the configured MLflow model alias and preprocessing artifacts from
  that registered model version's run. Startup errors are logged; readiness
  and predictions return 503 until a matching model bundle loads.
- `Dockerfile.model-server` and `requirements-serving.txt` define the separate
  inference image. The test suite's HTTP client is in `requirements-dev.txt`.
- `docker-compose.yml` adds `model-server`; the old monitoring services are
  isolated behind the `legacy-monitoring` profile.
- `compose.observability.yml` joins the model server to the external
  observability network (default `observability_default`; override with
  `OBSERVABILITY_NETWORK`).
- Data DAG output now puts each split set and its preprocessing artifacts in a
  unique run directory. Training and MLflow tracking require and use the
  matching artifacts. This avoids loading preprocessing from another training
  run.
- Tests cover the data handoff, training tracking, and model-server API.
- README and Sprint 4 trackers describe this integration and show Sprint 4
  in progress.

## Validation already completed

In the Airflow image:

- `docker compose config --quiet` passed.
- `tests/test_data.py` passed 6/6.
- `tests/test_training.py` passed 16/16.
- `tests/test_model_server.py` initially could not import FastAPI in the
  Airflow image because its installed email-validator was incompatible.
  The dedicated model-server image builds and imports the server successfully;
  its serving API tests passed 3/3 after installing the declared `httpx`
  test dependency in a temporary container. No email-validator dependency was
  needed in the serving image.
- A commit to the observability repository branch was denied by runtime
  authorization. No remote retry or workaround was attempted.

No Project 102 application services or observability services were started.
No shared-stack scrape or Grafana test has run. The observability branch has
not yet been changed.

## Remaining work

1. Review Project 102 diffs, especially lifecycle/model-load behavior and the
   newly unique processed-data output paths.
2. If the code changes, rebuild the dedicated model-server image and rerun
   `tests/test_model_server.py`. The image is Python 3.9 with MLflow 3.1.4 and
   scikit-learn 1.6.1. The test-only `httpx` dependency is in `requirements-dev.txt`.
3. With authorization, on `rats786/observability:feat/observability-initial-setup`, add a
   Prometheus static scrape job targeting `model-server:8000` and a provisioned
   Grafana dashboard for `model_server_requests_total` and
   `model_server_request_duration_seconds`. Keep `job_name` stable, e.g.
   `project-102-model-server`. The Grafana datasource UID is `prometheus` and
   the dashboard provisioning directory is already configured.
4. After the branch changes are authorized and present, validate the
   Prometheus config with `promtool check config`; after both
   stacks are running on the same daemon, confirm `up{job="project-102-model-server"}`
   returns 1, send valid and invalid `/predict` requests, confirm request and
   latency metrics change, and verify the dashboard renders those series.
5. Update Sprint 4 trackers only for outcomes actually verified. Report
   runtime and network limitations accurately. Do not delete named volumes;
   use ordinary `docker compose down` after validation.

## Proposed commands (run only after execution approval)

From `projects/project-102-mlops-pipeline`:

```sh
docker compose build model-server
docker compose run --rm --no-deps --user root \
  -v ./tests:/app/tests:ro \
  -v /etc/ssl/certs/ca-certificates.crt:/tmp/ca.crt:ro \
  -e PIP_CERT=/tmp/ca.crt \
  --entrypoint /bin/sh model-server -c \
  'python -m pip install --no-cache-dir "httpx>=0.26.0" &&
   python -m unittest discover -s tests -p test_model_server.py -v'
```

An earlier test attempt targeted the Airflow scheduler image and failed during
FastAPI import. For serving tests, explicitly run the built `model-server`
image with the tests bind-mounted as above.

For the integration, first validate the observability repo's Compose and
Prometheus config, then start its `compose.yaml` stack. Start Project 102's
required MLflow dependencies and model server with:

```sh
docker compose -f docker-compose.yml -f compose.observability.yml \
  up -d postgres minio minio-create-bucket mlflow model-server
```

If the registry has no model with matching preprocessing artifacts, run the
data and training DAGs first and check `/health` before sending predictions.
Do not pass `--volumes` to either stack's `down` command.

## Important limitations

- The observability branch is a separate private repository. Its scrape job
  and dashboard are not committed; they require authorized access before
  integration can pass.
- The previous MLflow registry and MinIO state may not exist in a fresh Docker
  daemon. A registered model alone is insufficient without the run's logged
  preprocessing artifacts.
- These metrics establish serving operation, not model accuracy, data drift,
  logs, or traces.
