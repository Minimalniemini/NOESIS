import time
import board
import adafruit_vl53l1x

from picamera2 import Picamera2
from noesis.core.event_bus import EventBus
from noesis.processing.signal_processor import SignalProcessor
from noesis.processing.visual_processor import VisualProcessor
from noesis.recording.multimodal_recorder import MultimodalRecorder


DURATION = 30
DISTANCE_INTERVAL = 0.1
VISUAL_INTERVAL = 0.2

bus = EventBus()

distance_processor = SignalProcessor()
visual_processor = VisualProcessor()

i2c = board.I2C()
distance_sensor = adafruit_vl53l1x.VL53L1X(i2c)

camera = Picamera2()

recorder = None
distance_started = False
start_time = None
elapsed = 0


def process_distance(data):
    result = distance_processor.process(data)
    bus.publish("distance_processed", result)


def process_visual(data):
    result = visual_processor.process(data)
    bus.publish("visual_frame_processed", result)


def log_distance(data):
    print(
        f"[{data['timestamp']:.3f}] "
        f"[{data['source']}] "
        f"Raw: {data['distance_cm']:.2f} cm | "
        f"Filtered: {data['filtered_cm']:.2f} cm | "
        f"{data['hysteresis_state']}"
    )


def log_visual(data):
    if data["mean_change"] is None:
        print(f"[{data['source']}] Initial frame")
        return

    print(
        f"[{data['timestamp']:.3f}] "
        f"[{data['source']}] "
        f"Mean change: {data['mean_change']:.2f} | "
        f"Max change: {data['max_change']}"
    )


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

    recorder.register_stream(
        "distance_01",
        [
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
        [
            "frame_shape",
            "mean_change",
            "max_change"
        ]
    )

    bus.subscribe("distance_measured", process_distance)
    bus.subscribe("visual_frame_captured", process_visual)

    bus.subscribe("distance_processed", recorder.record)
    bus.subscribe("distance_processed", log_distance)

    bus.subscribe("visual_frame_processed", recorder.record)
    bus.subscribe("visual_frame_processed", log_visual)

    print("NOESIS - Multimodal Data Recording")
    print(f"Session ID: {recorder.session_id}")

    start_time = time.perf_counter()

    next_distance = start_time
    next_visual = start_time

    while time.perf_counter() - start_time < DURATION:

        now = time.perf_counter()

        if now >= next_distance:

            if distance_sensor.data_ready:

                distance = distance_sensor.distance
                distance_sensor.clear_interrupt()

                if distance is not None:

                    bus.publish(
                        "distance_measured",
                        {
                            "source": "distance_01",
                            "timestamp": time.time(),
                            "distance_cm": distance
                        }
                    )

                next_distance = now + DISTANCE_INTERVAL

        if now >= next_visual:

            frame = camera.capture_array()

            bus.publish(
                "visual_frame_captured",
                {
                    "source": "camera_01",
                    "timestamp": time.time(),
                    "frame": frame
                }
            )

            next_visual = now + VISUAL_INTERVAL

        time.sleep(0.001)

except KeyboardInterrupt:
    print("\nExperiment stopped")

finally:

    if start_time is not None:
        elapsed = time.perf_counter() - start_time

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

    distance_count = recorder.sample_counts["distance_01"]
    visual_count = recorder.sample_counts["camera_01"]

    print("\nExperiment results")

    print(f"Duration: {elapsed:.3f} s")
    print(f"Distance samples: {distance_count}")
    print(f"Visual frames: {visual_count}")
    print(f"Total recorded events: {recorder.event_id}")

    print(f"Distance rate: {distance_count / elapsed:.2f} Hz")
    print(f"Visual rate: {visual_count / elapsed:.2f} FPS")

    print(f"\nSession directory: {recorder.directory}")