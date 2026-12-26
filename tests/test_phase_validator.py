import unittest
from copy import deepcopy

from noesis.experimental.phase_validator import (
    ExperimentalPhaseValidator,
)


class TestExperimentalPhaseValidator(unittest.TestCase):

    def setUp(self):
        self.validator = ExperimentalPhaseValidator()

    def marker(self, name, timestamp):
        return {
            "marker": name,
            "acquisition_elapsed_s": timestamp,
        }

    def validate(self, *events):
        markers = [
            self.marker(name, timestamp)
            for name, timestamp in events
        ]

        return self.validator.validate(markers)

    def issue_codes(self, result):
        return [
            issue["code"]
            for issue in result["issues"]
        ]

    def test_static_only(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("EXPERIMENT_END", 10),
        )

        self.assertEqual(result["status"], "VALID")
        self.assertEqual(len(result["phases"]), 1)
        self.assertEqual(
            result["phases"][0]["state"], "STATIC"
        )
        self.assertEqual(
            result["phases"][0]["duration_s"], 10
        )

    def test_complete_movement_cycle(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MOVEMENT_START", 5),
            ("MOVEMENT_END", 15),
            ("EXPERIMENT_END", 20),
        )

        self.assertEqual(result["status"], "VALID")

        self.assertEqual(
            [p["state"] for p in result["phases"]],
            ["STATIC", "DYNAMIC", "STATIC"],
        )

        self.assertEqual(
            [p["duration_s"] for p in result["phases"]],
            [5, 10, 5],
        )

    def test_multiple_movement_cycles(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MOVEMENT_START", 5),
            ("MOVEMENT_END", 10),
            ("MOVEMENT_START", 15),
            ("MOVEMENT_END", 20),
            ("EXPERIMENT_END", 25),
        )

        self.assertEqual(result["status"], "VALID")

        self.assertEqual(
            [p["state"] for p in result["phases"]],
            [
                "STATIC",
                "DYNAMIC",
                "STATIC",
                "DYNAMIC",
                "STATIC",
            ],
        )

    def test_unmatched_movement_end(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MOVEMENT_END", 10),
            ("EXPERIMENT_END", 20),
        )

        self.assertEqual(
            result["status"], "VALID_WITH_WARNINGS"
        )

        self.assertIn(
            "UNMATCHED_MOVEMENT_END",
            self.issue_codes(result),
        )

        self.assertEqual(
            result["phases"][0]["state"], "UNCERTAIN"
        )

    def test_duplicate_movement_start(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MOVEMENT_START", 5),
            ("MOVEMENT_START", 10),
            ("MOVEMENT_END", 15),
            ("EXPERIMENT_END", 20),
        )

        self.assertIn(
            "DUPLICATE_MOVEMENT_START",
            self.issue_codes(result),
        )

        self.assertEqual(
            result["phases"][1]["state"], "UNCERTAIN"
        )

    def test_unclosed_movement_phase(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MOVEMENT_START", 5),
            ("EXPERIMENT_END", 20),
        )

        self.assertIn(
            "UNCLOSED_MOVEMENT_PHASE",
            self.issue_codes(result),
        )

        self.assertEqual(
            result["phases"][-1]["state"], "UNCERTAIN"
        )

    def test_manual_marker_is_neutral(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MANUAL_MARKER", 5),
            ("EXPERIMENT_END", 10),
        )

        self.assertEqual(result["status"], "VALID")
        self.assertEqual(len(result["phases"]), 1)
        self.assertEqual(
            result["phases"][0]["state"], "STATIC"
        )

    def test_manual_marker_does_not_start_movement(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MANUAL_MARKER", 5),
            ("MOVEMENT_END", 10),
            ("EXPERIMENT_END", 15),
        )

        self.assertIn(
            "UNMATCHED_MOVEMENT_END",
            self.issue_codes(result),
        )

        phase = result["phases"][0]

        self.assertEqual(phase["state"], "UNCERTAIN")
        self.assertEqual(phase["start_s"], 0)
        self.assertEqual(phase["end_s"], 10)

    def test_automatic_termination(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("EXPERIMENT_END", 120),
        )

        self.assertEqual(
            result["termination"], "AUTOMATIC"
        )

    def test_controlled_stop(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("EXPERIMENT_STOP", 10),
            ("EXPERIMENT_END", 10),
        )

        self.assertEqual(result["status"], "VALID")
        self.assertEqual(
            result["termination"], "CONTROLLED_STOP"
        )

    def test_interrupted_experiment(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("EXPERIMENT_INTERRUPTED", 5),
            ("EXPERIMENT_END", 5),
        )

        self.assertEqual(result["status"], "VALID")
        self.assertEqual(
            result["termination"], "INTERRUPTED"
        )

    def test_empty_sequence(self):
        result = self.validator.validate([])

        self.assertEqual(result["status"], "INVALID")
        self.assertIn(
            "EMPTY_SEQUENCE",
            self.issue_codes(result),
        )

    def test_missing_initial_start(self):
        result = self.validate(
            ("MOVEMENT_START", 5),
            ("EXPERIMENT_END", 10),
        )

        self.assertEqual(result["status"], "INVALID")
        self.assertIn(
            "MISSING_INITIAL_START",
            self.issue_codes(result),
        )

    def test_missing_final_end(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MOVEMENT_START", 5),
        )

        self.assertEqual(result["status"], "INVALID")
        self.assertIn(
            "MISSING_FINAL_END",
            self.issue_codes(result),
        )

    def test_non_monotonic_timestamps(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("MOVEMENT_START", 10),
            ("MOVEMENT_END", 5),
            ("EXPERIMENT_END", 20),
        )

        self.assertEqual(result["status"], "INVALID")
        self.assertIn(
            "NON_MONOTONIC_TIMESTAMP",
            self.issue_codes(result),
        )

    def test_unknown_marker(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("UNKNOWN_EVENT", 5),
            ("EXPERIMENT_END", 10),
        )

        self.assertEqual(result["status"], "INVALID")
        self.assertIn(
            "UNKNOWN_MARKER",
            self.issue_codes(result),
        )

    def test_invalid_timestamp(self):
        for timestamp in [-1, float("nan"), float("inf")]:

            with self.subTest(timestamp=timestamp):

                result = self.validate(
                    ("EXPERIMENT_START", 0),
                    ("MANUAL_MARKER", timestamp),
                    ("EXPERIMENT_END", 10),
                )

                self.assertEqual(
                    result["status"], "INVALID"
                )

                self.assertIn(
                    "INVALID_TIMESTAMP",
                    self.issue_codes(result),
                )

    def test_invalid_marker_structure(self):
        result = self.validator.validate([
            {"marker": "EXPERIMENT_START"},
        ])

        self.assertEqual(result["status"], "INVALID")

        self.assertIn(
            "INVALID_MARKER_STRUCTURE",
            self.issue_codes(result),
        )

    def test_marker_after_termination(self):
        result = self.validate(
            ("EXPERIMENT_START", 0),
            ("EXPERIMENT_STOP", 5),
            ("MOVEMENT_START", 6),
            ("EXPERIMENT_END", 7),
        )

        self.assertIn(
            "MARKER_AFTER_TERMINATION",
            self.issue_codes(result),
        )

    def test_original_data_preserved(self):
        markers = [
            self.marker("EXPERIMENT_START", 0),
            self.marker("MOVEMENT_START", 5),
            self.marker("MOVEMENT_END", 10),
            self.marker("EXPERIMENT_END", 15),
        ]

        original = deepcopy(markers)

        self.validator.validate(markers)

        self.assertEqual(markers, original)


if __name__ == "__main__":
    unittest.main()