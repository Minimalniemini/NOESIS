import time
import unittest

from unittest.mock import patch
from noesis.diagnostics.resource_monitor import ResourceMonitor


class TestResourceMonitor(unittest.TestCase):

    def setUp(self):
        self.monitor = ResourceMonitor()

    def test_sample_structure(self):
        result = self.monitor.sample()

        expected_fields = {
            "timestamp",
            "elapsed_s",
            "system_cpu_pct",
            "process_cpu_pct",
            "process_cpu_normalised_pct",
            "system_ram_pct",
            "system_ram_available_mib",
            "process_ram_mib",
            "cpu_temperature_c"
        }

        self.assertEqual(set(result), expected_fields)

    def test_system_cpu_range(self):
        result = self.monitor.sample()

        self.assertGreaterEqual(result["system_cpu_pct"], 0)
        self.assertLessEqual(result["system_cpu_pct"], 100)

    def test_process_cpu_non_negative(self):
        result = self.monitor.sample()

        self.assertGreaterEqual(result["process_cpu_pct"], 0)

    def test_cpu_normalisation(self):
        self.monitor.cpu_count = 4

        with patch.object(
            self.monitor.process,
            "cpu_percent",
            return_value=150.0
        ):
            result = self.monitor.sample()

        self.assertEqual(result["process_cpu_pct"], 150.0)
        self.assertEqual(
            result["process_cpu_normalised_pct"],
            37.5
        )

    def test_system_ram_range(self):
        result = self.monitor.sample()

        self.assertGreaterEqual(result["system_ram_pct"], 0)
        self.assertLessEqual(result["system_ram_pct"], 100)

        self.assertGreaterEqual(
            result["system_ram_available_mib"], 0
        )

    def test_process_memory(self):
        result = self.monitor.sample()

        self.assertGreater(result["process_ram_mib"], 0)

    def test_elapsed_time(self):
        first = self.monitor.sample()

        time.sleep(0.01)

        second = self.monitor.sample()

        self.assertGreaterEqual(first["elapsed_s"], 0)
        self.assertGreater(
            second["elapsed_s"],
            first["elapsed_s"]
        )

    def test_temperature_conversion(self):
        with patch(
            "pathlib.Path.read_text",
            return_value="48500\n"
        ):
            temperature = self.monitor.read_temperature()

        self.assertEqual(temperature, 48.5)

    def test_temperature_unavailable(self):
        with patch(
            "pathlib.Path.read_text",
            side_effect=OSError
        ):
            temperature = self.monitor.read_temperature()

        self.assertIsNone(temperature)

    def test_invalid_temperature(self):
        with patch(
            "pathlib.Path.read_text",
            return_value="invalid"
        ):
            temperature = self.monitor.read_temperature()

        self.assertIsNone(temperature)


if __name__ == "__main__":
    unittest.main()