from picamera2 import Picamera2
from statistics import mean, stdev
import time

DURATION = 10

camera = Picamera2()
capture_times = []

try:
    config = camera.create_video_configuration(
        main={"size": (640, 480), "format": "RGB888"}
    )

    camera.configure(config)
    camera.start()

    time.sleep(2)

    print("NOESIS - Continuous Visual Acquisition")
    print("Recording measurements...")

    start_time = time.perf_counter()

    while time.perf_counter() - start_time < DURATION:
        capture_start = time.perf_counter()

        frame = camera.capture_array()

        capture_end = time.perf_counter()

        capture_times.append(
            capture_end - capture_start
        )

    elapsed = time.perf_counter() - start_time
    frame_count = len(capture_times)

    print("\nExperiment results")
    print(f"Duration: {elapsed:.3f} s")
    print(f"Frames captured: {frame_count}")
    print(f"Actual FPS: {frame_count / elapsed:.2f}")
    print(f"Mean capture time: {mean(capture_times)*1000:.2f} ms")
    print(f"Min capture time: {min(capture_times)*1000:.2f} ms")
    print(f"Max capture time: {max(capture_times)*1000:.2f} ms")

    if frame_count > 1:
        print(f"Standard deviation: {stdev(capture_times)*1000:.2f} ms")

finally:
    camera.close()