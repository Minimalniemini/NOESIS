import unittest
from copy import deepcopy

from noesis.analysis.phase_analyzer import PhaseAnalyzer


class TestPhaseAnalyzer(unittest.TestCase):

    def setUp(self):

        self.phases = [
            {
                "phase_id": 1,
                "state": "STATIC",
                "start_s": 0.0,
                "end_s": 10.0,
            },
            {
                "phase_id": 2,
                "state": "DYNAMIC",
                "start_s": 10.0,
                "end_s": 20.0,
            },
            {
                "phase_id": 3,
                "state": "UNCERTAIN",
                "start_s": 20.0,
                "end_s": 30.0,
            },
        ]

        self.analyzer = PhaseAnalyzer(self.phases)

    def record(self, timestamp, value):

        return {
            "acquisition_elapsed_s": timestamp,
            "value": value,
        }

    def test_static_assignment(self):

        phase = self.analyzer.find_phase(5.0)

        self.assertEqual(phase["phase_id"], 1)
        self.assertEqual(phase["state"], "STATIC")

    def test_dynamic_assignment(self):

        phase = self.analyzer.find_phase(15.0)

        self.assertEqual(phase["phase_id"], 2)
        self.assertEqual(phase["state"], "DYNAMIC")

    def test_uncertain_assignment(self):

        phase = self.analyzer.find_phase(25.0)

        self.assertEqual(phase["phase_id"], 3)
        self.assertEqual(phase["state"], "UNCERTAIN")

    def test_initial_boundary(self):

        phase = self.analyzer.find_phase(0.0)

        self.assertEqual(phase["phase_id"], 1)

    def test_internal_boundary(self):

        phase = self.analyzer.find_phase(10.0)

        self.assertEqual(phase["phase_id"], 2)

    def test_second_internal_boundary(self):

        phase = self.analyzer.find_phase(20.0)

        self.assertEqual(phase["phase_id"], 3)

    def test_final_boundary(self):

        phase = self.analyzer.find_phase(30.0)

        self.assertEqual(phase["phase_id"], 3)

    def test_before_experiment(self):

        self.assertIsNone(
            self.analyzer.find_phase(-0.1)
        )

    def test_after_experiment(self):

        self.assertIsNone(
            self.analyzer.find_phase(30.1)
        )

    def test_gap_between_phases(self):

        phases = deepcopy(self.phases)

        phases[1]["start_s"] = 12.0

        analyzer = PhaseAnalyzer(phases)

        self.assertIsNone(
            analyzer.find_phase(11.0)
        )

    def test_unassigned_record_preserved(self):

        records = [
            self.record(35.0, 12.0)
        ]

        result = self.analyzer.assign_records(records)

        self.assertEqual(len(result), 1)
        self.assertIsNone(result[0]["phase_id"])
        self.assertEqual(
            result[0]["phase_state"],
            "UNASSIGNED",
        )
        self.assertEqual(result[0]["value"], 12.0)

    def test_invalid_timestamp(self):

        for value in [
            float("nan"),
            float("inf"),
            "invalid",
        ]:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.analyzer.find_phase(value)

    def test_empty_phases(self):

        with self.assertRaises(ValueError):

            PhaseAnalyzer([])

    def test_duplicate_phase_id(self):

        phases = deepcopy(self.phases)

        phases[1]["phase_id"] = 1

        with self.assertRaises(ValueError):

            PhaseAnalyzer(phases)

    def test_invalid_phase_state(self):

        phases = deepcopy(self.phases)

        phases[0]["state"] = "UNKNOWN"

        with self.assertRaises(ValueError):

            PhaseAnalyzer(phases)

    def test_invalid_phase_boundaries(self):

        for end in [
            -1.0,
            0.0,
            float("nan"),
            float("inf"),
        ]:

            with self.subTest(end=end):

                phases = deepcopy(self.phases)

                phases[0]["end_s"] = end

                with self.assertRaises(ValueError):

                    PhaseAnalyzer(phases)

    def test_overlapping_phases(self):

        phases = deepcopy(self.phases)

        phases[1]["start_s"] = 9.0

        with self.assertRaises(ValueError):

            PhaseAnalyzer(phases)

    def test_duration_calculation(self):

        for phase in self.analyzer.phases:

            self.assertEqual(
                phase["duration_s"], 10.0
            )

    def test_descriptive_statistics(self):

        result = self.analyzer.describe(
            [1, 2, 3, 4, 5]
        )

        self.assertEqual(result["total_count"], 5)
        self.assertEqual(result["valid_count"], 5)
        self.assertEqual(result["mean"], 3.0)
        self.assertEqual(result["median"], 3.0)
        self.assertAlmostEqual(
            result["std"], 2 ** 0.5
        )
        self.assertEqual(result["min"], 1.0)
        self.assertEqual(result["max"], 5.0)
        self.assertEqual(result["range"], 4.0)

    def test_numeric_strings(self):

        result = self.analyzer.describe(
            ["1.5", "2.5", "3.5"]
        )

        self.assertEqual(result["valid_count"], 3)
        self.assertEqual(result["mean"], 2.5)

    def test_zero_is_valid(self):

        result = self.analyzer.describe([0, 0, 0])

        self.assertEqual(result["valid_count"], 3)
        self.assertEqual(result["mean"], 0.0)
        self.assertEqual(result["std"], 0.0)

    def test_missing_values(self):

        result = self.analyzer.describe(
            [1, None, "", " ", 3]
        )

        self.assertEqual(result["total_count"], 5)
        self.assertEqual(result["valid_count"], 2)
        self.assertEqual(result["missing_count"], 3)
        self.assertEqual(result["invalid_count"], 0)
        self.assertEqual(result["mean"], 2.0)

    def test_invalid_values(self):

        result = self.analyzer.describe([
            1,
            "invalid",
            float("nan"),
            float("inf"),
            float("-inf"),
            3,
        ])

        self.assertEqual(result["total_count"], 6)
        self.assertEqual(result["valid_count"], 2)
        self.assertEqual(result["invalid_count"], 4)
        self.assertEqual(result["mean"], 2.0)

    def test_empty_statistics(self):

        result = self.analyzer.describe([])

        self.assertEqual(result["total_count"], 0)
        self.assertEqual(result["valid_count"], 0)

        for field in [
            "mean",
            "median",
            "std",
            "min",
            "max",
            "range",
        ]:

            self.assertIsNone(result[field])

    def test_all_values_missing(self):

        result = self.analyzer.describe(
            [None, "", " "]
        )

        self.assertEqual(result["missing_count"], 3)
        self.assertEqual(result["valid_count"], 0)
        self.assertIsNone(result["mean"])

    def test_single_value_statistics(self):

        result = self.analyzer.describe([7.5])

        self.assertEqual(result["mean"], 7.5)
        self.assertEqual(result["median"], 7.5)
        self.assertEqual(result["std"], 0.0)
        self.assertEqual(result["range"], 0.0)

    def test_phase_summary(self):

        records = [
            self.record(1.0, 10),
            self.record(2.0, 20),
            self.record(11.0, 30),
            self.record(12.0, 50),
            self.record(21.0, 100),
        ]

        result = self.analyzer.summarize_phases(
            records, ["value"]
        )

        self.assertEqual(result["total_records"], 5)
        self.assertEqual(result["assigned_records"], 5)
        self.assertEqual(result["unassigned_records"], 0)

        static, dynamic, uncertain = result["phases"]

        self.assertEqual(static["record_count"], 2)
        self.assertEqual(dynamic["record_count"], 2)
        self.assertEqual(uncertain["record_count"], 1)

        self.assertEqual(
            static["metrics"]["value"]["mean"], 15.0
        )

        self.assertEqual(
            dynamic["metrics"]["value"]["mean"], 40.0
        )

        self.assertEqual(
            uncertain["metrics"]["value"]["mean"], 100.0
        )

    def test_record_rate(self):

        records = [
            self.record(1.0, 10),
            self.record(2.0, 20),
        ]

        result = self.analyzer.summarize_phases(
            records, ["value"]
        )

        self.assertAlmostEqual(
            result["phases"][0]["records_per_second"],
            0.2,
        )

    def test_empty_phase_preserved(self):

        records = [
            self.record(1.0, 10)
        ]

        result = self.analyzer.summarize_phases(
            records, ["value"]
        )

        self.assertEqual(len(result["phases"]), 3)

        dynamic = result["phases"][1]

        self.assertEqual(dynamic["record_count"], 0)
        self.assertEqual(dynamic["records_per_second"], 0)
        self.assertIsNone(
            dynamic["metrics"]["value"]["mean"]
        )

    def test_unassigned_count(self):

        records = [
            self.record(1.0, 10),
            self.record(15.0, 20),
            self.record(35.0, 30),
        ]

        result = self.analyzer.summarize_phases(
            records, ["value"]
        )

        self.assertEqual(result["total_records"], 3)
        self.assertEqual(result["assigned_records"], 2)
        self.assertEqual(result["unassigned_records"], 1)

    def test_multiple_metrics(self):

        records = [
            {
                "acquisition_elapsed_s": 1.0,
                "distance": 10,
                "interval": 100,
            },
            {
                "acquisition_elapsed_s": 2.0,
                "distance": 20,
                "interval": 102,
            },
        ]

        result = self.analyzer.summarize_phases(
            records,
            ["distance", "interval"],
        )

        metrics = result["phases"][0]["metrics"]

        self.assertEqual(
            metrics["distance"]["mean"], 15.0
        )

        self.assertEqual(
            metrics["interval"]["mean"], 101.0
        )

    def test_original_records_preserved(self):

        records = [
            self.record(1.0, 10),
            self.record(15.0, 20),
        ]

        original = deepcopy(records)

        self.analyzer.summarize_phases(
            records, ["value"]
        )

        self.assertEqual(records, original)

    def test_original_phases_preserved(self):

        original = deepcopy(self.phases)

        PhaseAnalyzer(self.phases)

        self.assertEqual(self.phases, original)


if __name__ == "__main__":
    unittest.main()