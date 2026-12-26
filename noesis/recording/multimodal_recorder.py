import csv
import time

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


class MultimodalRecorder:

    COMMON_FIELDS = [
        "Session_ID",
        "Sample_ID",
        "Event_ID",
        "Timestamp_UTC",
        "Elapsed_s",
        "Sensor_ID"
    ]

    def __init__(self, directory="data/processed"):

        self.session_id = uuid4().hex
        self.start_time = time.monotonic()
        self.event_id = 0

        timestamp = datetime.now(timezone.utc).strftime(
            "%Y%m%d_%H%M%S"
        )

        self.directory = Path(directory) / (
            f"session_{timestamp}_{self.session_id[:8]}"
        )

        self.directory.mkdir(parents=True, exist_ok=False)

        self.streams = {}
        self.sample_counts = {}
        self.closed = False

    def register_stream(self, sensor_id, fields):

        if self.closed:
            raise RuntimeError("Recorder is closed")

        if sensor_id in self.streams:
            raise ValueError(f"Stream already registered: {sensor_id}")

        fields = list(fields)

        if len(fields) != len(set(fields)):
            raise ValueError("Duplicate field names")

        if set(fields) & set(self.COMMON_FIELDS):
            raise ValueError("Reserved field name")

        filepath = self.directory / f"{sensor_id}.csv"

        file = filepath.open(
            "x",
            newline="",
            encoding="utf-8"
        )

        try:
            writer = csv.DictWriter(
                file,
                fieldnames=self.COMMON_FIELDS + fields
            )

            writer.writeheader()
            file.flush()

        except Exception:
            file.close()
            raise

        self.streams[sensor_id] = {
            "file": file,
            "writer": writer,
            "fields": fields
        }

        self.sample_counts[sensor_id] = 0

    def record(self, data):

        if self.closed:
            raise RuntimeError("Recorder is closed")

        sensor_id = data["source"]

        if sensor_id not in self.streams:
            raise ValueError(f"Unknown stream: {sensor_id}")

        stream = self.streams[sensor_id]

        timestamp = datetime.fromtimestamp(
            data["timestamp"],
            tz=timezone.utc
        ).isoformat()

        elapsed = time.monotonic() - self.start_time

        sample_id = self.sample_counts[sensor_id] + 1
        event_id = self.event_id + 1

        row = {
            "Session_ID": self.session_id,
            "Sample_ID": sample_id,
            "Event_ID": event_id,
            "Timestamp_UTC": timestamp,
            "Elapsed_s": round(elapsed, 6),
            "Sensor_ID": sensor_id
        }

        for field in stream["fields"]:
            row[field] = data[field]

        stream["writer"].writerow(row)
        stream["file"].flush()

        self.sample_counts[sensor_id] = sample_id
        self.event_id = event_id

    def close(self):

        if self.closed:
            return

        for stream in self.streams.values():
            stream["file"].close()

        self.closed = True