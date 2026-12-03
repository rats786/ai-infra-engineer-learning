"""Data validation checks for the Project 102 tabular pipeline."""

from __future__ import annotations

import json
import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd


logger = logging.getLogger(__name__)


class DataValidationError(ValueError):
    """Raised when a dataset fails its configured quality gates."""


class DataValidator:
    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}

    @staticmethod
    def validate_schema(
        df: pd.DataFrame, expected_schema: dict[str, str]
    ) -> tuple[bool, list[str]]:
        issues: list[str] = []
        missing = sorted(set(expected_schema) - set(df.columns))
        if missing:
            issues.append(f"Missing columns: {missing}")

        for column, expected_dtype in expected_schema.items():
            if column not in df.columns:
                continue
            actual_dtype = str(df[column].dtype)
            if actual_dtype != expected_dtype:
                issues.append(
                    f"Column '{column}' expected dtype '{expected_dtype}', got '{actual_dtype}'"
                )
        return not issues, issues

    def validate_completeness(
        self, df: pd.DataFrame, required_columns: list[str]
    ) -> tuple[bool, dict[str, Any]]:
        max_missing = float(self.config.get("max_missing_percentage", 0.0))
        issues: list[str] = []
        column_report: dict[str, Any] = {}

        for column in required_columns:
            if column not in df.columns:
                issues.append(f"Required column '{column}' not found")
                continue
            null_count = int(df[column].isna().sum())
            null_percentage = (null_count / len(df) * 100) if len(df) else 100.0
            column_report[column] = {
                "null_count": null_count,
                "null_percentage": round(null_percentage, 2),
            }
            if null_percentage > max_missing:
                issues.append(
                    f"Column '{column}' has {null_percentage:.2f}% missing values "
                    f"(maximum: {max_missing:.2f}%)"
                )

        report = {
            "is_valid": not issues,
            "columns": column_report,
            "issues": issues,
        }
        return not issues, report

    @staticmethod
    def validate_ranges(
        df: pd.DataFrame, range_config: dict[str, tuple[float, float]]
    ) -> tuple[bool, dict[str, Any]]:
        issues: list[str] = []
        columns: dict[str, Any] = {}

        for column, (minimum, maximum) in range_config.items():
            if column not in df.columns:
                issues.append(f"Column '{column}' not found for range validation")
                continue
            values = pd.to_numeric(df[column], errors="coerce")
            invalid = values.isna() | (values < minimum) | (values > maximum)
            violation_count = int(invalid.sum())
            columns[column] = {
                "min_expected": minimum,
                "max_expected": maximum,
                "violations": violation_count,
            }
            if violation_count:
                issues.append(
                    f"Column '{column}' has {violation_count} values outside "
                    f"[{minimum}, {maximum}]"
                )

        report = {"is_valid": not issues, "columns": columns, "issues": issues}
        return not issues, report

    def run_validation(
        self,
        df: pd.DataFrame,
        validation_config: dict[str, Any] | None = None,
        report_path: str | Path | None = None,
    ) -> dict[str, Any]:
        if df.empty:
            raise DataValidationError("Cannot validate an empty dataset.")

        config = validation_config or self.config
        checks: dict[str, Any] = {}
        all_valid = True

        if "schema" in config:
            passed, issues = self.validate_schema(df, config["schema"])
            checks["schema"] = {"passed": passed, "issues": issues}
            all_valid &= passed

        if "required_columns" in config:
            passed, report = self.validate_completeness(
                df, config["required_columns"]
            )
            checks["completeness"] = report
            all_valid &= passed

        if "ranges" in config:
            passed, report = self.validate_ranges(df, config["ranges"])
            checks["ranges"] = report
            all_valid &= passed

        validation_report = {
            "validation_timestamp": datetime.now(timezone.utc).isoformat(),
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "validations": checks,
            "overall_passed": bool(all_valid),
        }

        if report_path:
            destination = Path(report_path)
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_text(
                json.dumps(validation_report, indent=2), encoding="utf-8"
            )

        logger.info("Validation completed; passed=%s", all_valid)
        if not all_valid:
            raise DataValidationError(
                f"Data quality checks failed: {json.dumps(checks, sort_keys=True)}"
            )
        return validation_report
