import json
from pathlib import Path
from datetime import datetime


class ProgressTracker:
    def __init__(self, progress_file):
        self.progress_file = Path(progress_file)
        self.progress_file.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

    def load(self):
        if not self.progress_file.exists():
            return []

        with open(self.progress_file, "r", encoding="utf-8") as file:
            return json.load(file)

    def save(self, record):
        records = self.load()
        records.append(record)

        temp_file = self.progress_file.with_suffix(".tmp")

        with open(temp_file, "w", encoding="utf-8") as file:
            json.dump(records, file, indent=2)

        temp_file.replace(self.progress_file)

    def record_success(
        self,
        dataset,
        batch,
        rows,
        parquet_size_bytes,
        elapsed_seconds,
    ):
        record = {
            "dataset": dataset,
            "batch": batch,
            "rows": rows,
            "parquet_size_bytes": parquet_size_bytes,
            "elapsed_seconds": round(elapsed_seconds, 2),
            "status": "SUCCESS",
            "timestamp": datetime.now().isoformat(),
        }

        self.save(record)

    def successful_batches(self):
        return {
            (record["dataset"], record["batch"])
            for record in self.load()
            if record.get("status") == "SUCCESS"
        }
