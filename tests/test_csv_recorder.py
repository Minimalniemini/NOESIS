import csv
import time
import unittest

from tempfile import TemporaryDirectory
from noesis.recording.csv_recorder import CSVRecorder


class TestCSVRecorder(unittest.TestCase):

    def setUp(self):
        self.temp_dir = TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.recorder = CSVRecorder(self.temp_dir.name)
        self.addCleanup(self.recorder.close)

    def create_sample(self, distance=20.5):
        return {
            "source": "distance_01",
            "timestamp": time.time(),
            "distance_cm": distance
        }

    def read_rows(self):
        with self.recorder.filepath.open(
            newline="", encoding="utf-8"
        ) as file:
            return list(csv.DictReader(file))

    def test_file_creation(self):
        self.assertTrue(self.recorder.filepath.exists())

    def test_csv_headers(self):
        with self.recorder.filepath.open(
            newline="", encoding="utf-8"
        ) as file:
            headers = next(csv.reader(file))

        self.assertEqual(headers, [
            "Session_ID",
            "Sample_ID",
            "Timestamp_UTC",
            "Elapsed_s",
            "Sensor_ID",
            "Raw_cm"
        ])

    def test_record_measurement(self):
        self.recorder.record(self.create_sample(20.5))

        rows = self.read_rows()

        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["Sensor_ID"], "distance_01")
        self.assertEqual(float(rows[0]["Raw_cm"]), 20.5)

    def test_sample_numbering(self):
        for distance in [25.0, 20.0, 15.0]:
            self.recorder.record(self.create_sample(distance))

        rows = self.read_rows()

        self.assertEqual(
            [int(row["Sample_ID"]) for row in rows],
            [1, 2, 3]
        )

    def test_unique_sessions(self):
        second = CSVRecorder(self.temp_dir.name)
        self.addCleanup(second.close)

        self.assertNotEqual(
            self.recorder.session_id,
            second.session_id
        )

        self.assertNotEqual(
            self.recorder.filepath,
            second.filepath
        )

    def test_elapsed_time(self):
        self.recorder.record(self.create_sample())
        time.sleep(0.01)
        self.recorder.record(self.create_sample())

        rows = self.read_rows()

        self.assertGreaterEqual(float(rows[0]["Elapsed_s"]), 0)

        self.assertGreater(
            float(rows[1]["Elapsed_s"]),
            float(rows[0]["Elapsed_s"])
        )


if __name__ == "__main__":
    unittest.main()