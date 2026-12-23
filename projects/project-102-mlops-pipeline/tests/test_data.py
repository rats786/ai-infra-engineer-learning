"""Tests for the Project 102 data pipeline."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import pandas as pd

from src.data.ingestion import CSVDataSource, DataIngestionPipeline
from src.data.preprocessing import DataPreprocessor, split_and_preprocess
from src.data.validation import DataValidationError, DataValidator


def sample_frame() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "age": list(range(20, 40)),
            "annual_income": list(range(40000, 80000, 2000)),
            "account_tenure_months": list(range(6, 46, 2)),
            "region": ["north", "south"] * 10,
            "target": [0, 1] * 10,
        }
    )


class DataPipelineTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_directory = tempfile.TemporaryDirectory()
        self.base_path = Path(self.temp_directory.name)

    def tearDown(self) -> None:
        self.temp_directory.cleanup()

    def test_csv_ingestion_pipeline(self) -> None:
        source_path = self.base_path / "source.csv"
        sample_frame().to_csv(source_path, index=False)
        output_path = self.base_path / "raw" / "ingested.csv"

        pipeline = DataIngestionPipeline()
        pipeline.add_source(CSVDataSource({"file_path": str(source_path)}))
        metadata = pipeline.run(str(output_path))

        self.assertTrue(output_path.is_file())
        self.assertEqual(metadata["total_rows"], 20)
        self.assertEqual(pd.read_csv(output_path).shape, (20, 5))

    def test_csv_source_rejects_missing_file(self) -> None:
        source = CSVDataSource(
            {"file_path": str(self.base_path / "missing.csv")}
        )
        with self.assertRaises(FileNotFoundError):
            source.connect()

    def test_validation_rejects_invalid_data(self) -> None:
        frame = sample_frame()
        frame.loc[0, "age"] = 150
        frame.loc[1, "region"] = None
        report_path = self.base_path / "validation.json"
        validator = DataValidator({"max_missing_percentage": 0})

        with self.assertRaises(DataValidationError):
            validator.run_validation(
                frame,
                {
                    "required_columns": ["age", "region"],
                    "ranges": {"age": (18, 100)},
                },
                report_path=report_path,
            )

        self.assertTrue(report_path.is_file())
        self.assertFalse(
            json.loads(report_path.read_text())["overall_passed"]
        )

    def test_preprocessing_is_reproducible_and_reusable(self) -> None:
        source_path = self.base_path / "source.csv"
        sample_frame().to_csv(source_path, index=False)
        output_dir = self.base_path / "processed"
        artifacts_dir = self.base_path / "artifacts"

        result = split_and_preprocess(
            source_path,
            output_dir,
            artifacts_dir,
            target_column="target",
        )

        train = pd.read_csv(result["train_path"])
        validation = pd.read_csv(result["validation_path"])
        test = pd.read_csv(result["test_path"])
        self.assertEqual(len(train) + len(validation) + len(test), 20)
        self.assertTrue(train.columns.equals(validation.columns))
        self.assertTrue(train.columns.equals(test.columns))
        self.assertTrue(train["target"].notna().all())

        loaded = DataPreprocessor.load_artifacts(artifacts_dir)
        transformed = loaded.transform(
            sample_frame().drop(columns=["target"]).iloc[:2]
        )
        self.assertEqual(transformed.shape[0], 2)
        self.assertEqual(len(loaded.feature_names), transformed.shape[1])

    def test_preprocessing_requires_target_column(self) -> None:
        source_path = self.base_path / "source.csv"
        sample_frame().drop(columns=["target"]).to_csv(
            source_path, index=False
        )

        with self.assertRaisesRegex(ValueError, "Target column"):
            split_and_preprocess(
                source_path,
                self.base_path / "processed",
                self.base_path / "artifacts",
                target_column="target",
            )

    def test_dag_publishes_separate_matching_artifacts(self) -> None:
        from dags.data_pipeline import preprocess_data

        source = self.base_path / "source.csv"
        sample_frame().to_csv(source, index=False)

        class TaskInstance:
            def xcom_pull(self, task_ids):
                return {"output_path": str(source)}

        with patch.dict("os.environ", {"PROCESSED_DATA_DIR": str(self.base_path / "processed")}):
            first = preprocess_data(ti=TaskInstance(), ds="2026-12-23")
            second = preprocess_data(ti=TaskInstance(), ds="2026-12-23")
        self.assertNotEqual(first["train_path"], second["train_path"])
        for result in (first, second):
            split_dir = Path(result["train_path"]).parent
            self.assertEqual(Path(result["pipeline_path"]).parent, split_dir / "preprocessing")
            self.assertTrue(Path(result["pipeline_path"]).is_file())
            self.assertTrue(Path(result["test_path"]).is_file())


if __name__ == "__main__":
    unittest.main()
