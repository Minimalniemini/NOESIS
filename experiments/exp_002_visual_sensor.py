from picamera2 import Picamera2
import time

camera = Picamera2()

try:
    config = camera.create_video_configuration(
        main={"size": (640, 480), "format": "RGB888"}
    )

    camera.configure(config)
    camera.start()

    time.sleep(2)

    frame = camera.capture_array()

    print("NOESIS - Visual Sensor Acquisition")
    print(f"Frame shape: {frame.shape}")
    print(f"Data type: {frame.dtype}")
    print(f"Minimum value: {frame.min()}")
    print(f"Maximum value: {frame.max()}")
    print(f"Mean value: {frame.mean():.2f}")

finally:
    camera.close()