"""CSV data ingestion for the Project 102 learning pipeline."""

from __future__ import annotations

import logging
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd


logger = logging.getLogger(__name__)


class CSVDataSource:
    """Load a local CSV file or a pandas-supported URL."""

    def __init__(self, config: dict[str, Any]):
        self.source_name = "CSVSource"
        self.config = config
        self.file_path = config.get("file_path")
        self.url = config.get("url")

        if bool(self.file_path) == bool(self.url):
            raise ValueError("Configure exactly one of 'file_path' or 'url'.")

    def connect(self) -> None:
        if self.url:
            return

        path = Path(self.file_path).expanduser()
        if not path.is_file():
            raise FileNotFoundError(f"CSV source does not exist: {path}")

    def fetch_data(self, **kwargs: Any) -> pd.DataFrame:
        source = self.url or str(Path(self.file_path).expanduser())
        frame = pd.read_csv(source, **kwargs)
        if frame.empty:
            raise ValueError(f"CSV source contains no rows: {source}")
        logger.info("Loaded %d rows and %d columns from %s", len(frame), len(frame.columns), source)
        return frame

    def disconnect(self) -> None:
        return None


class DataIngestionPipeline:
    """Coordinate one or more CSV sources and persist a combined raw dataset."""

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = config or {}
        self.sources: list[CSVDataSource] = []

    def add_source(self, source: CSVDataSource) -> None:
        if not isinstance(source, CSVDataSource):
            raise TypeError("DataIngestionPipeline currently supports CSVDataSource.")
        self.sources.append(source)

    def run(self, output_path: str) -> dict[str, Any]:
        if not self.sources:
            raise ValueError("Add at least one data source before running ingestion.")

        frames: list[pd.DataFrame] = []
        source_metadata: list[dict[str, Any]] = []

        for source in self.sources:
            try:
                source.connect()
                frame = source.fetch_data()
                frames.append(frame)
                source_metadata.append(
                    {
                        "name": source.source_name,
                        "rows": len(frame),
                        "columns": list(frame.columns),
                    }
                )
            finally:
                source.disconnect()

        combined = pd.concat(frames, ignore_index=True) if len(frames) > 1 else frames[0]
        destination = Path(output_path)
        destination.parent.mkdir(parents=True, exist_ok=True)
        combined.to_csv(destination, index=False)

        metadata = {
            "ingestion_timestamp": datetime.now(timezone.utc).isoformat(),
            "sources": source_metadata,
            "total_rows": len(combined),
            "column_count": len(combined.columns),
            "output_path": str(destination),
            "file_size_bytes": destination.stat().st_size,
        }
        logger.info("Ingestion complete: %s", metadata)
        return metadata
