import time
import statistics
import board
import adafruit_vl53l1x

from picamera2 import Picamera2
from noesis.core.event_bus import EventBus
from noesis.processing.signal_processor import SignalProcessor
from noesis.processing.visual_processor import VisualProcessor
from noesis.recording.multimodal_recorder import MultimodalRecorder
from noesis.diagnostics.resource_monitor import ResourceMonitor
from noesis.experimental.event_markers import EventMarkers


DURATION = 120
DISTANCE_INTERVAL = 0.1
VISUAL_INTERVAL = 0.2
RESOURCE_INTERVAL = 1.0

bus = EventBus()

distance_processor = SignalProcessor()
visual_processor = VisualProcessor()
markers = EventMarkers()

i2c = board.I2C()
distance_sensor = adafruit_vl53l1x.VL53L1X(i2c)

camera = Picamera2()

recorder = None
monitor = None

distance_started = False
experiment_started = False
start_time = None
elapsed = 0

previous_timestamps = {}

sampling_intervals = {
    "distance_01": [],
    "camera_01": [],
    "system_01": []
}


def add_timing(data):

    source = data["source"]
    acquired = data["acquired_monotonic"]

    previous = previous_timestamps.get(source)

    interval_ms = None

    if previous is not None:

        interval_ms = (acquired - previous) * 1000

        sampling_intervals[source].append(interval_ms)

    previous_timestamps[source] = acquired

    return {
        **data,
        "acquisition_elapsed_s": round(
            acquired - start_time, 6
        ),
        "sampling_interval_ms": (
            round(interval_ms, 4)
            if interval_ms is not None
            else None
        )
    }


def process_distance(data):

    result = distance_processor.process(data)
    result = add_timing(result)

    bus.publish("distance_processed", result)


def process_visual(data):

    result = visual_processor.process(data)

    result["acquired_monotonic"] = data[
        "acquired_monotonic"
    ]

    result = add_timing(result)

    bus.publish("visual_frame_processed", result)


def process_resources(data):

    result = add_timing(data)

    bus.publish("resources_processed", result)


def log_resources(data):

    print(
        f"[{data['acquisition_elapsed_s']:.1f}s] "
        f"System CPU: {data['system_cpu_pct']:.1f}% | "
        f"NOESIS CPU: "
        f"{data['process_cpu_normalised_pct']:.2f}% | "
        f"RAM: {data['process_ram_mib']:.2f} MiB | "
        f"Temperature: {data['cpu_temperature_c']} C"
    )


def record_marker(data):

    marker_data = {
        **data,
        "acquisition_elapsed_s": round(
            data["acquired_monotonic"] - start_time,
            6
        )
    }

    recorder.record(marker_data)

    print(
        f"\n[MARKER] "
        f"{marker_data['acquisition_elapsed_s']:.3f} s | "
        f"{marker_data['marker']} | "
        f"{marker_data['origin']}"
    )


def print_sampling_statistics(sensor_id, target_ms):

    intervals = sampling_intervals[sensor_id]

    if not intervals:
        return

    mean_interval = statistics.mean(intervals)

    jitter = statistics.pstdev(intervals)

    mean_error = mean_interval - target_ms

    print(f"\n{sensor_id}")
    print(f"Target interval: {target_ms:.2f} ms")
    print(f"Mean interval: {mean_interval:.4f} ms")
    print(f"Minimum interval: {min(intervals):.4f} ms")
    print(f"Maximum interval: {max(intervals):.4f} ms")
    print(f"Jitter (SD): {jitter:.4f} ms")
    print(f"Mean interval error: {mean_error:.4f} ms")


try:

    config = camera.create_video_configuration(
        main={"size": (640, 480), "format": "RGB888"}
    )

    camera.configure(config)
    camera.start()

    time.sleep(2)

    distance_sensor.start_ranging()
    distance_started = True

    recorder = MultimodalRecorder()

    timing_fields = [
        "acquisition_elapsed_s",
        "sampling_interval_ms"
    ]

    recorder.register_stream(
        "distance_01",
        timing_fields + [
            "distance_cm",
            "filtered_cm",
            "baseline_state",
            "average_state",
            "hysteresis_state",
            "window_samples"
        ]
    )

    recorder.register_stream(
        "camera_01",
        timing_fields + [
            "frame_shape",
            "mean_change",
            "max_change"
        ]
    )

    recorder.register_stream(
        "system_01",
        timing_fields + [
            "system_cpu_pct",
            "process_cpu_pct",
            "process_cpu_normalised_pct",
            "system_ram_pct",
            "system_ram_available_mib",
            "process_ram_mib",
            "cpu_temperature_c"
        ]
    )

    recorder.register_stream(
        "experiment_markers",
        [
            "marker",
            "origin",
            "acquisition_elapsed_s"
        ]
    )

    bus.subscribe(
        "distance_measured",
        process_distance
    )

    bus.subscribe(
        "visual_frame_captured",
        process_visual
    )

    bus.subscribe(
        "resources_measured",
        process_resources
    )

    bus.subscribe(
        "distance_processed",
        recorder.record
    )

    bus.subscribe(
        "visual_frame_processed",
        recorder.record
    )

    bus.subscribe(
        "resources_processed",
        recorder.record
    )

    bus.subscribe(
        "resources_processed",
        log_resources
    )

    bus.subscribe(
        "experiment_marker",
        record_marker
    )

    print("NOESIS - Experimental Event Markers")
    print(f"Session ID: {recorder.session_id}")

    print("\nKeyboard controls:")
    print("S - Movement start")
    print("E - Movement end")
    print("M - Manual marker")
    print("Q - Stop experiment")
    print(f"\nMaximum duration: {DURATION} seconds")

    monitor = ResourceMonitor()

    with markers:

        start_time = time.monotonic()

        next_distance = start_time
        next_visual = start_time
        next_resource = start_time + RESOURCE_INTERVAL

        bus.publish(
            "experiment_marker",
            markers.create_marker("EXPERIMENT_START")
        )

        experiment_started = True

        while time.monotonic() - start_time < DURATION:

            # Experimental keyboard annotations

            marker = markers.poll()

            if marker is not None:

                bus.publish(
                    "experiment_marker",
                    marker
                )

                if marker["marker"] == "EXPERIMENT_STOP":
                    break

            # Distance acquisition

            now = time.monotonic()

            if now >= next_distance:

                if distance_sensor.data_ready:

                    distance = distance_sensor.distance
                    acquired = time.monotonic()
                    timestamp = time.time()

                    distance_sensor.clear_interrupt()

                    if distance is not None:

                        bus.publish(
                            "distance_measured",
                            {
                                "source": "distance_01",
                                "timestamp": timestamp,
                                "acquired_monotonic": acquired,
                                "distance_cm": distance
                            }
                        )

                    next_distance = (
                        now + DISTANCE_INTERVAL
                    )

            # Visual acquisition

            now = time.monotonic()

            if now >= next_visual:

                frame = camera.capture_array()

                acquired = time.monotonic()
                timestamp = time.time()

                bus.publish(
                    "visual_frame_captured",
                    {
                        "source": "camera_01",
                        "timestamp": timestamp,
                        "acquired_monotonic": acquired,
                        "frame": frame
                    }
                )

                next_visual = now + VISUAL_INTERVAL

            # Resource monitoring

            now = time.monotonic()

            if now >= next_resource:

                resource_data = monitor.sample()

                resource_data["source"] = "system_01"

                resource_data["acquired_monotonic"] = (
                    time.monotonic()
                )

                bus.publish(
                    "resources_measured",
                    resource_data
                )

                next_resource = now + RESOURCE_INTERVAL

            time.sleep(0.001)

except KeyboardInterrupt:

    print("\nExperiment interrupted")

    if experiment_started:

        bus.publish(
            "experiment_marker",
            markers.create_marker(
                "EXPERIMENT_INTERRUPTED"
            )
        )

finally:

    try:

        if experiment_started:

            end_marker = markers.create_marker(
                "EXPERIMENT_END"
            )

            elapsed = (
                end_marker["acquired_monotonic"]
                - start_time
            )

            bus.publish(
                "experiment_marker",
                end_marker
            )

    finally:

        try:

            if distance_started:
                distance_sensor.stop_ranging()

        finally:

            try:
                camera.close()

            finally:

                if recorder is not None:
                    recorder.close()


if elapsed > 0 and recorder is not None:

    print("\nExperiment results")
    print(f"Duration: {elapsed:.3f} s")

    for sensor_id, count in recorder.sample_counts.items():

        if sensor_id == "experiment_markers":

            print(f"{sensor_id}: {count} events")

        else:

            print(
                f"{sensor_id}: {count} samples | "
                f"Rate: {count / elapsed:.4f} Hz"
            )

    print(f"Total recorded events: {recorder.event_id}")

    print("\nSampling statistics")

    print_sampling_statistics("distance_01", 100)
    print_sampling_statistics("camera_01", 200)
    print_sampling_statistics("system_01", 1000)

    print(f"\nSession directory: {recorder.directory}")