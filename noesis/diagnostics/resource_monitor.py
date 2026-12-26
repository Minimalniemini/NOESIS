import time
import psutil

from pathlib import Path


class ResourceMonitor:

    def __init__(self):

        self.process = psutil.Process()
        self.start_time = time.monotonic()
        self.cpu_count = psutil.cpu_count(logical=True) or 1

        self.temperature_path = Path(
            "/sys/class/thermal/thermal_zone0/temp"
        )

        # Initialise CPU utilisation measurements
        psutil.cpu_percent(interval=None)
        self.process.cpu_percent(interval=None)

    def read_temperature(self):

        try:
            value = self.temperature_path.read_text().strip()
            return round(float(value) / 1000, 2)

        except (OSError, ValueError):
            return None

    def sample(self):

        memory = psutil.virtual_memory()

        system_cpu = psutil.cpu_percent(interval=None)
        process_cpu = self.process.cpu_percent(interval=None)

        process_memory = self.process.memory_info().rss

        return {
            "timestamp": time.time(),
            "elapsed_s": round(
                time.monotonic() - self.start_time, 6
            ),
            "system_cpu_pct": system_cpu,
            "process_cpu_pct": process_cpu,
            "process_cpu_normalised_pct": round(
                process_cpu / self.cpu_count, 2
            ),
            "system_ram_pct": memory.percent,
            "system_ram_available_mib": round(
                memory.available / (1024 ** 2), 2
            ),
            "process_ram_mib": round(
                process_memory / (1024 ** 2), 2
            ),
            "cpu_temperature_c": self.read_temperature()
        }