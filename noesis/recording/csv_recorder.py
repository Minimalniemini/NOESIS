import csv
import time

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


class CSVRecorder:

    def __init__(self, directory="data/raw"):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True)

        self.session_id = uuid4().hex
        self.start_time = time.monotonic()
        self.sample_id = 0

        timestamp = datetime.now(timezone.utc).strftime(
            "%Y%m%d_%H%M%S"
        )

        self.filepath = self.directory / (
            f"distance_{timestamp}_{self.session_id[:8]}.csv"
        )

        self.file = self.filepath.open(
            "x", newline="", encoding="utf-8"
        )

        self.writer = csv.writer(self.file)

        self.writer.writerow([
            "Session_ID",
            "Sample_ID",
            "Timestamp_UTC",
            "Elapsed_s",
            "Sensor_ID",
            "Raw_cm"
        ])

        self.file.flush()

    def record(self, data):
        self.sample_id += 1

        timestamp = datetime.fromtimestamp(
            data["timestamp"], tz=timezone.utc
        ).isoformat()

        elapsed = time.monotonic() - self.start_time

        self.writer.writerow([
            self.session_id,
            self.sample_id,
            timestamp,
            round(elapsed, 6),
            data["source"],
            data["distance_cm"]
        ])

        self.file.flush()

    def close(self):
        self.file.close()