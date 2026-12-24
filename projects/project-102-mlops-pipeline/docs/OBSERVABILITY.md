# Project 102 Observability Integration

This document describes how Project 102 integrates with the shared Prometheus and Grafana observability stack using the **shared discovery** approach.

## Overview

Project 102 uses the **shared discovery** model for its own monitoring configurations. Instead of maintaining separate Prometheus and Grafana configuration files, Project 102 publishes its registration files into a common directory outside both repos. This allows other projects to discover Project 102's metrics and dashboards without requiring core observability changes.

## Architecture Flow

```mermaid
flowchart TB
    subgraph ApplicationLayer
        A[Model Server /metrics endpoint]
    end
    
    subgraph PrometheusLayer
        B[Prometheus container]
        C[TsDB Time Series DB]
    end
    
    subgraph GrafanaLayer
        D[Grafana dashboard]
        E[Browser panel]
    end
    
    H[$OBSERVABILITY_REGISTRATION_DIR/targets/ and dashboards/]
    
    A -->|/metrics scrape| B
    B -->|store time series| C
    D -->|query Prometheus| B
    E -->|render| D
    H -.->B
    H -.->D
    
    style ApplicationLayer fill:#7289da,color:#fff,stroke:#5156a1,stroke-width:2px
    style PrometheusLayer fill:#7bc2c5,color:#fff,stroke:#4d8c93,stroke-width:2px
    style GrafanaLayer fill:#8e7cc5,color:#fff,stroke:#6b5eb3,stroke-width:2px
```

## Files and Configuration

### Registration files (file-based discovery)

| File | Location | Purpose | Example |
|------|----------|---------|--------|
| `monitoring/prometheus/project-102-targets.json` | Project 102 worktree | Prometheus target group definition | `{ "labels": { "job": "project-102-model-server" } }` |

### Dashboard files (Grafana provisioning)

| File | Location | Purpose |
|------|----------|---------|
| `monitoring/grafana/provisioning/dashboards/mlops-dashboard.json` | Project 102 worktree | Grafana dashboard definition |

### Shared registration directory

The shared discovery mechanism uses a common directory for publishing files:

```bash
# Default shared registration directory
$HOME/.local/share/observability/registrations/targets/
$HOME/.local/share/observability/registrations/dashboards/
```

When these files are published, they are:
1. **Bound to a common volume** by the observability Compose configuration
2. **Mounted read-only** into the Prometheus container as `targets` and `dashboards`
3. **Discovered via file-based scraping** (Prometheus) or **provisioning** (Grafana)

## Atomic publish procedure

To publish a new target or dashboard:

```bash
# Example: Publishing a target
echo '{
  "labels": { "job": "project-102-model-server", "instance": "model-server:8000" }
}' > monitoring/prometheus/project-102-targets.json

# Publish atomically to shared registration directory
cp monitoring/prometheus/project-102-targets.json /tmp/target-$(date +%s).json && mv /tmp/target-*.json "$HOME/.local/share/observability/registrations/targets/"

# Recreate Prometheus services (required for bind mount to take effect)
docker compose restart prometheus container-name
```

## Key concepts

### File-based scraping (`targets/*.json`)

- **Definition**: Prometheus discovers target groups from JSON/YAML files under `targets/<data_source_uid>/` or the generic `targets/` directory.
- Each target group has a unique `labels.job` value that becomes the **job name** in the scrape config.
- For Project 102, the default job is `project-102-model-server`.

### Grafana provisioning (`dashboards/{data_source_uid}/`)

- **Definition**: Grafana pulls dashboards from directories named after datasource UIDs under `provisioning/dashboards/<datasource_uid>/dashboards.{json/yaml}`.
- Each dashboard gets a globally unique **uid** (e.g., `project-102-model-server`).
- The default Prometheus datasource has `datasourceUID = "prometheus"`.

### Shared discovery contract

| Field | Required | Example |
|-------|----------|--------|
| `job_name` (Prometheus) | Yes | `project-102-model-server` |
| `labels.job` (file-SD) | Yes | `{ "job": "project-102-model-server" }` |
| `datasourceUID` (Grafana) | Yes | `"prometheus"` |
| `uid` (Grafana dashboard) | Yes | `"project-102-model-server"` |

## Verification and troubleshooting

### Check Prometheus targets page

```bash
# Navigate to http://127.0.0.1:9090/targets in browser
# Expected status: UP with state `healthy`
```

### Query health in Prometheus

```bash
curl -s http://localhost:9090/api/v1/targets | jq '.items[] | {name,.labels.job,up}'
# Expected: {"status":"UP","labels":{"job":"model-server"}}
```

### Check Grafana provisioning

- If dashboards are missing, ensure files exist in `dashboards/{datasource_uid}/` directory.
- Ensure Docker services have been restarted (bind mounts require restart to take effect).
- Grafana polling takes ~30s to discover provisioned dashboards (default 30s poll interval).

## Shared-discovery workflow for Project 102

### Publishing a new target

```bash
# In Project 102 worktree (projects/project-102-mlops-pipeline)
echo '{
  "labels": { "job": "project-102-model-server", "instance": "model-server:8000" }
}' > monitoring/prometheus/project-102-targets.json

# Publish atomically to shared registration directory
cp monitoring/prometheus/project-102-targets.json /tmp/target-$(date +%s).json && mv /tmp/target-*.json "$HOME/.local/share/observability/registrations/targets/"

# Recreate Prometheus services (required for bind mount)
docker compose restart prometheus-container-name
```

### Publishing a new dashboard

```bash
# In Project 102 worktree
cp monitoring/grafana/provisioning/dashboards/mlops-dashboard.json grafana/provisioning/dashboards/

# Publish atomically to shared registration directory
cp monitoring/grafana/provisioning/dashboards/mlops-dashboard.json /tmp/dashboard-$(date +%s).json && mv /tmp/dashboard-*.json "$HOME/.local/share/observability/registrations/dashboards/"

# Recreate Grafana services (required for provisioning)
docker compose restart grafana-container-name
```

## Key takeaways

- **Prometheus pulls metrics** from targets at configurable intervals (default 15s).
- **File-based scraping** uses `targets/*.json` target groups with a unique `labels.job`.
- **Grafana provisioning** uses `dashboards/{data_source_uid}/` files with a unique dashboard UID and the Prometheus datasourceUID.
- **Shared discovery** requires publishing files atomically to a common directory and then restarting services.
- **Project 102 publishes only registration files**; it never modifies core observability configuration in the main observability repo.

