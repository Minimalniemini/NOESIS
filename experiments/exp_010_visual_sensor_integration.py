import time
from picamera2 import Picamera2

from noesis.core.event_bus import EventBus
from noesis.processing.visual_processor import VisualProcessor


DURATION = 20
INTERVAL = 0.2

bus = EventBus()
processor = VisualProcessor()
camera = Picamera2()


def process_frame(data):
    result = processor.process(data)
    bus.publish("visual_frame_processed", result)


def log_result(data):
    if data["mean_change"] is None:
        print(f"[{data['source']}] Initial frame")
        return

    print(
        f"[{data['source']}] "
        f"Mean change: {data['mean_change']:.2f} | "
        f"Max change: {data['max_change']}"
    )


bus.subscribe("visual_frame_captured", process_frame)
bus.subscribe("visual_frame_processed", log_result)


try:
    config = camera.create_video_configuration(
        main={"size": (640, 480), "format": "RGB888"}
    )

    camera.configure(config)
    camera.start()

    time.sleep(2)

    print("NOESIS - Visual Sensor Integration")

    start_time = time.perf_counter()

    while time.perf_counter() - start_time < DURATION:

        frame = camera.capture_array()

        bus.publish("visual_frame_captured", {
            "source": "camera_01",
            "timestamp": time.time(),
            "frame": frame
        })

        time.sleep(INTERVAL)

except KeyboardInterrupt:
    print("\nExperiment stopped")

finally:
    camera.close()