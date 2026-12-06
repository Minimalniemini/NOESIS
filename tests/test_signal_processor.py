import unittest

from noesis.processing.signal_processor import SignalProcessor


class TestSignalProcessor(unittest.TestCase):

    def setUp(self):
        self.processor = SignalProcessor()

    def sample(self, distance, source="distance_01"):
        return {
            "source": source,
            "timestamp": 0.0,
            "distance_cm": distance
        }

    def test_baseline_classification(self):
        result = self.processor.process(self.sample(15))

        self.assertEqual(result["baseline_state"], "OBSTACLE")

        result = self.processor.process(self.sample(25))

        self.assertEqual(result["baseline_state"], "CLEAR")

    def test_moving_average(self):
        for distance in [10, 20, 30]:
            result = self.processor.process(self.sample(distance))

        self.assertAlmostEqual(result["filtered_cm"], 20.0)
        self.assertEqual(result["window_samples"], 3)

    def test_window_size(self):
        for distance in [10, 20, 30, 40, 50, 60]:
            result = self.processor.process(self.sample(distance))

        self.assertEqual(result["window_samples"], 5)
        self.assertAlmostEqual(result["filtered_cm"], 40.0)

    def test_hysteresis(self):
        distances = [19, 21, 23, 21, 19]

        expected = [
            "OBSTACLE",
            "OBSTACLE",
            "CLEAR",
            "CLEAR",
            "OBSTACLE"
        ]

        actual = []

        for distance in distances:
            result = self.processor.process(self.sample(distance))
            actual.append(result["hysteresis_state"])

        self.assertEqual(actual, expected)

    def test_initial_unknown_state(self):
        result = self.processor.process(self.sample(21))

        self.assertEqual(result["hysteresis_state"], "UNKNOWN")

    def test_sensor_isolation(self):
        self.processor.process(self.sample(10, "distance_01"))
        self.processor.process(self.sample(30, "distance_02"))

        result_a = self.processor.process(
            self.sample(12, "distance_01")
        )

        result_b = self.processor.process(
            self.sample(32, "distance_02")
        )

        self.assertAlmostEqual(result_a["filtered_cm"], 11.0)
        self.assertAlmostEqual(result_b["filtered_cm"], 31.0)

        self.assertEqual(result_a["hysteresis_state"], "OBSTACLE")
        self.assertEqual(result_b["hysteresis_state"], "CLEAR")

    def test_original_data_preserved(self):
        data = self.sample(20.5)
        original = data.copy()

        result = self.processor.process(data)

        self.assertEqual(data, original)
        self.assertEqual(result["distance_cm"], 20.5)
        self.assertEqual(result["source"], "distance_01")
        self.assertEqual(result["timestamp"], 0.0)

    def test_invalid_configuration(self):
        with self.assertRaises(ValueError):
            SignalProcessor(window_size=0)

        with self.assertRaises(ValueError):
            SignalProcessor(
                obstacle_threshold=22,
                clear_threshold=20
            )


if __name__ == "__main__":
    unittest.main()