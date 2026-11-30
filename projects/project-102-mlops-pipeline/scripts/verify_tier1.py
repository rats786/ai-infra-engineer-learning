import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import urlopen


PROJECT_DIR = Path(__file__).resolve().parent.parent
TIER1_SERVICES = ("postgres", "redis", "minio")
EXPECTED_PORTS = {"postgres": 5432, "redis": 6379, "minio-api": 9000, "minio-console": 9001}


class ValidationError(RuntimeError):
    pass


def run_docker(*args: str, timeout: int = 120) -> str:
    command = ["docker", "compose", *args]
    try:
        result = subprocess.run(
            command,
            cwd=PROJECT_DIR,
            env=os.environ.copy(),
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
    except FileNotFoundError as error:
        raise ValidationError("Docker is not available on PATH.") from error
    except subprocess.TimeoutExpired as error:
        raise ValidationError(f"Command timed out: {' '.join(command)}") from error

    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip()
        raise ValidationError(f"Command failed: {' '.join(command)}\n{detail}")
    return result.stdout.strip()


def validate_service_state() -> None:
    output = run_docker("ps", "--all", "--format", "json")
    containers = [json.loads(line) for line in output.splitlines() if line.strip()]
    services = {container["Service"]: container for container in containers}

    for service in TIER1_SERVICES:
        container = services.get(service)
        if container is None:
            raise ValidationError(f"{service} is not present in Docker Compose.")
        if container.get("State") != "running":
            raise ValidationError(
                f"{service} is {container.get('State', 'unknown')}, not running."
            )

    for service in ("postgres", "redis"):
        health = services[service].get("Health")
        if health != "healthy":
            raise ValidationError(f"{service} health is {health or 'unreported'}.")


def validate_postgres() -> None:
    readiness = run_docker(
        "exec",
        "-T",
        "postgres",
        "pg_isready",
        "-U",
        "airflow",
        "-d",
        "airflow",
    )
    if "accepting connections" not in readiness:
        raise ValidationError(f"PostgreSQL readiness failed: {readiness}")

    databases = run_docker(
        "exec",
        "-T",
        "postgres",
        "psql",
        "-U",
        "airflow",
        "-d",
        "postgres",
        "-Atc",
        "SELECT datname FROM pg_database WHERE datname IN ('airflow', 'mlflow') ORDER BY datname",
    )
    found = set(databases.splitlines())
    expected = {"airflow", "mlflow"}
    if found != expected:
        raise ValidationError(
            f"Expected PostgreSQL databases {sorted(expected)}, found {sorted(found)}."
        )


def validate_redis() -> None:
    response = run_docker("exec", "-T", "redis", "redis-cli", "ping")
    if response != "PONG":
        raise ValidationError(f"Redis ping returned {response!r}, expected 'PONG'.")


def validate_minio() -> None:
    try:
        with urlopen("http://localhost:9000/minio/health/live", timeout=10) as response:
            if response.status != 200:
                raise ValidationError(
                    f"MinIO health endpoint returned HTTP {response.status}."
                )
    except URLError as error:
        raise ValidationError(f"MinIO health endpoint is unreachable: {error}") from error

    initializer_output = run_docker(
        "run",
        "--rm",
        "--no-deps",
        "minio-create-bucket",
        timeout=180,
    )
    if "Bucket created successfully" not in initializer_output and "already exists" not in initializer_output:
        raise ValidationError(
            "MinIO initializer did not confirm mlflow-artifacts creation."
        )


def parse_port(value: str) -> int:
    if ":" in value:
        value = value.rsplit(":", 1)[1]
    return int(value)


def validate_ports() -> None:
    checks = (
        ("postgres", 5432),
        ("redis", 6379),
        ("minio", 9000),
        ("minio", 9001),
    )
    for service, expected_port in checks:
        published = parse_port(
            run_docker("port", service, str(expected_port)).splitlines()[0]
        )
        if published != expected_port:
            raise ValidationError(
                f"{service}:{expected_port} is published as host port {published}."
            )


def validate_volumes() -> None:
    config_text = run_docker("config", "--format", "json")
    config: dict[str, Any] = json.loads(config_text)
    volume_names = {
        details.get("name")
        for details in config.get("volumes", {}).values()
        if details.get("name")
    }
    expected_suffixes = (
        "postgres-db-volume",
        "minio-data",
    )
    missing = [
        suffix
        for suffix in expected_suffixes
        if not any(name.endswith(suffix) for name in volume_names)
    ]
    if missing:
        raise ValidationError(f"Missing Compose volume definitions: {missing}.")

    subprocess.run(
        [
            "docker",
            "volume",
            "inspect",
            *[
                name
                for name in volume_names
                if any(name.endswith(suffix) for suffix in expected_suffixes)
            ],
        ],
        check=True,
        capture_output=True,
        text=True,
        timeout=120,
    )


def stop_tier1() -> None:
    run_docker("stop", *TIER1_SERVICES, "minio-create-bucket")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate the Project 102 Tier 1 Docker Compose platform."
    )
    parser.add_argument(
        "--stop-after-validation",
        action="store_true",
        help="Stop only Tier 1 services after all validations pass.",
    )
    args = parser.parse_args()

    checks = (
        ("service state", validate_service_state),
        ("PostgreSQL", validate_postgres),
        ("Redis", validate_redis),
        ("MinIO and artifact bucket", validate_minio),
        ("published ports", validate_ports),
        ("persistent volumes", validate_volumes),
    )

    try:
        for label, check in checks:
            check()
            print(f"PASS: {label}")

        if args.stop_after_validation:
            stop_tier1()
            print("PASS: Tier 1 services stopped; named volumes preserved")
    except (ValidationError, subprocess.CalledProcessError) as error:
        print(f"FAIL: {error}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
