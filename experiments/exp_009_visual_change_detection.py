from picamera2 import Picamera2
import numpy as np
import time

DURATION = 20
INTERVAL = 0.2

camera = Picamera2()

try:
    config = camera.create_video_configuration(
        main={"size": (640, 480), "format": "RGB888"}
    )

    camera.configure(config)
    camera.start()

    time.sleep(2)

    previous_frame = camera.capture_array().astype(np.int16)

    print("NOESIS - Visual Change Detection")

    start_time = time.perf_counter()
    sample_id = 0

    while time.perf_counter() - start_time < DURATION:
        time.sleep(INTERVAL)

        current_frame = camera.capture_array().astype(np.int16)

        difference = np.abs(current_frame - previous_frame)

        mean_change = difference.mean()
        max_change = difference.max()

        sample_id += 1

        print(
            f"[{sample_id:03d}] "
            f"Mean change: {mean_change:.2f} | "
            f"Max change: {max_change}"
        )

        previous_frame = current_frame

finally:
    camera.close()