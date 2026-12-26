import csv
import unittest

from pathlib import Path
from tempfile import TemporaryDirectory

from noesis.validation.session_integrity import (
    SessionIntegrityValidator,
)


class TestSessionIntegrityValidator(unittest.TestCase):

    FIELDS = [
        "Session_ID",
        "Sample_ID",
        "Event_ID",
        "Timestamp_UTC",
        "Elapsed_s",
        "Sensor_ID",
        "acquisition_elapsed_s",
        "sampling_interval_ms",
        "value",
    ]

    def setUp(self):

        self.temp = TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)

        self.directory = Path(self.temp.name)

        self.schemas = {
            "distance_01": [
                "sampling_interval_ms",
                "value",
            ],
            "camera_01": [
                "sampling_interval_ms",
                "value",
            ],
        }

        self.validator = SessionIntegrityValidator(
            self.schemas
        )

        self.distance = [
            self.record("distance_01", 1, 1, 0.0),
            self.record("distance_01", 2, 3, 0.1, 100),
            self.record("distance_01", 3, 4, 0.2, 100),
        ]

        self.camera = [
            self.record("camera_01", 1, 2, 0.05),
            self.record("camera_01", 2, 5, 0.25, 200),
        ]

        self.write_session()

    def record(
        self,
        sensor,
        sample_id,
        event_id,
        acquired,
        interval="",
    ):

        return {
            "Session_ID": "test_session",
            "Sample_ID": sample_id,
            "Event_ID": event_id,
            "Timestamp_UTC": "2026-12-26T12:00:00+00:00",
            "Elapsed_s": acquired + 0.01,
            "Sensor_ID": sensor,
            "acquisition_elapsed_s": acquired,
            "sampling_interval_ms": interval,
            "value": 10,
        }

    def write_stream(self, stream, rows, fields=None):

        path = self.directory / f"{stream}.csv"

        if fields is None:
            fields = self.FIELDS

        with path.open(
            "w", newline="", encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fields,
                extrasaction="ignore",
            )

            writer.writeheader()
            writer.writerows(rows)

    def write_session(self):

        self.write_stream(
            "distance_01", self.distance
        )

        self.write_stream(
            "camera_01", self.camera
        )

    def validate(self):
        return self.validator.validate(self.directory)

    def assert_issue(self, code, status="INVALID"):

        result = self.validate()

        self.assertEqual(result["status"], status)

        self.assertIn(
            code,
            [issue["code"] for issue in result["issues"]],
        )

        return result

    def test_valid_session(self):

        result = self.validate()

        self.assertEqual(result["status"], "VALID")
        self.assertEqual(result["total_records"], 5)
        self.assertEqual(result["unique_event_ids"], 5)
        self.assertEqual(result["errors"], 0)
        self.assertEqual(result["warnings"], 0)

    def test_missing_stream(self):

        (self.directory / "camera_01.csv").unlink()

        self.assert_issue("MISSING_STREAM")

    def test_missing_columns(self):

        fields = [
            field for field in self.FIELDS
            if field != "Session_ID"
        ]

        self.write_stream(
            "distance_01", self.distance, fields
        )

        self.assert_issue("MISSING_COLUMNS")

    def test_duplicate_columns(self):

        self.write_stream(
            "distance_01",
            self.distance,
            self.FIELDS + ["Sample_ID"],
        )

        self.assert_issue("DUPLICATE_COLUMNS")

    def test_session_id_mismatch(self):

        self.camera[0]["Session_ID"] = "other_session"

        self.write_session()

        self.assert_issue("SESSION_ID_MISMATCH")

    def test_empty_session_id(self):

        self.distance[0]["Session_ID"] = ""

        self.write_session()

        self.assert_issue("EMPTY_SESSION_ID")

    def test_sensor_id_mismatch(self):

        self.distance[0]["Sensor_ID"] = "camera_01"

        self.write_session()

        self.assert_issue("SENSOR_ID_MISMATCH")

    def test_invalid_sample_sequence(self):

        self.distance[1]["Sample_ID"] = 5

        self.write_session()

        self.assert_issue("INVALID_SAMPLE_SEQUENCE")

    def test_invalid_sample_id(self):

        self.distance[1]["Sample_ID"] = "invalid"

        self.write_session()

        self.assert_issue("INVALID_SAMPLE_ID")

    def test_duplicate_event_id(self):

        self.camera[0]["Event_ID"] = 1

        self.write_session()

        self.assert_issue("DUPLICATE_EVENT_ID")

    def test_event_sequence_gap(self):

        self.camera[1]["Event_ID"] = 6

        self.write_session()

        self.assert_issue("EVENT_SEQUENCE_GAP")

    def test_invalid_event_id(self):

        self.camera[0]["Event_ID"] = 0

        self.write_session()

        self.assert_issue("INVALID_EVENT_ID")

    def test_invalid_acquisition_timestamp(self):

        for value in [
            "",
            "invalid",
            -1,
            float("nan"),
            float("inf"),
        ]:

            with self.subTest(value=value):

                self.distance[1][
                    "acquisition_elapsed_s"
                ] = value

                self.write_session()

                self.assert_issue("INVALID_TIMESTAMP")

    def test_invalid_utc_timestamp(self):

        self.distance[0]["Timestamp_UTC"] = "invalid"

        self.write_session()

        self.assert_issue("INVALID_UTC_TIMESTAMP")

    def test_non_utc_timestamp(self):

        self.distance[0]["Timestamp_UTC"] = (
            "2026-12-26T12:00:00+01:00"
        )

        self.write_session()

        self.assert_issue("INVALID_UTC_TIMESTAMP")

    def test_invalid_elapsed_time(self):

        self.distance[1]["Elapsed_s"] = -1

        self.write_session()

        self.assert_issue("INVALID_ELAPSED_TIME")

    def test_non_monotonic_elapsed_time(self):

        self.distance[2]["Elapsed_s"] = 0.05

        self.write_session()

        self.assert_issue(
            "NON_MONOTONIC_ELAPSED_TIME"
        )

    def test_non_monotonic_acquisition_time(self):

        self.distance[2]["acquisition_elapsed_s"] = 0.05

        self.write_session()

        self.assert_issue("NON_MONOTONIC_TIME")

    def test_global_non_monotonic_time(self):

        self.camera[0]["acquisition_elapsed_s"] = 0.15
        self.camera[1]["sampling_interval_ms"] = 100

        self.write_session()

        self.assert_issue("GLOBAL_NON_MONOTONIC_TIME")

    def test_equal_global_timestamps_allowed(self):

        self.camera[0]["acquisition_elapsed_s"] = 0.0
        self.camera[1]["sampling_interval_ms"] = 250

        self.write_session()

        self.assertEqual(
            self.validate()["status"], "VALID"
        )

    def test_interval_mismatch(self):

        self.distance[1]["sampling_interval_ms"] = 110

        self.write_session()

        self.assert_issue("INTERVAL_MISMATCH")

    def test_interval_rounding_tolerance(self):

        self.distance[1]["sampling_interval_ms"] = (
            100.001
        )

        self.write_session()

        self.assertEqual(
            self.validate()["status"], "VALID"
        )

    def test_invalid_interval(self):

        self.distance[1]["sampling_interval_ms"] = ""

        self.write_session()

        self.assert_issue("INVALID_INTERVAL")

    def test_unexpected_first_interval(self):

        self.distance[0]["sampling_interval_ms"] = 100

        self.write_session()

        self.assert_issue("UNEXPECTED_FIRST_INTERVAL")

    def test_empty_stream_warning(self):

        self.distance[0]["Event_ID"] = 1
        self.distance[1]["Event_ID"] = 2
        self.distance[2]["Event_ID"] = 3

        self.camera = []

        self.write_session()

        self.assert_issue(
            "EMPTY_STREAM",
            status="VALID_WITH_WARNINGS",
        )

    def test_invalid_row_structure(self):

        path = self.directory / "distance_01.csv"

        with path.open("a", encoding="utf-8") as file:
            file.write("incomplete,row\n")

        self.assert_issue("INVALID_ROW_STRUCTURE")

    def test_empty_configuration(self):

        with self.assertRaises(ValueError):

            SessionIntegrityValidator({})

    def test_invalid_tolerance(self):

        for tolerance in [
            -1,
            float("nan"),
            float("inf"),
        ]:

            with self.subTest(tolerance=tolerance):

                with self.assertRaises(ValueError):

                    SessionIntegrityValidator(
                        self.schemas,
                        interval_tolerance_ms=tolerance,
                    )

    def test_original_files_preserved(self):

        before = {
            path.name: path.read_bytes()
            for path in self.directory.glob("*.csv")
        }

        self.validate()

        after = {
            path.name: path.read_bytes()
            for path in self.directory.glob("*.csv")
        }

        self.assertEqual(before, after)


if __name__ == "__main__":
    unittest.main()