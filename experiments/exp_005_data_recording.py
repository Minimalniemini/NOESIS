import time
import board
import adafruit_vl53l1x

from noesis.core.event_bus import EventBus
from noesis.recording.csv_recorder import CSVRecorder


bus = EventBus()

i2c = board.I2C()
sensor = adafruit_vl53l1x.VL53L1X(i2c)

recorder = CSVRecorder()


def log_distance(data):
    print(
        f"[LOGGER] {data['source']}: "
        f"{data['distance_cm']:.2f} cm"
    )


bus.subscribe("distance_measured", recorder.record)
bus.subscribe("distance_measured", log_distance)

print("NOESIS - Data recording experiment")
print(f"Session: {recorder.session_id}")
print(f"Recording to: {recorder.filepath}")

try:
    sensor.start_ranging()

    while True:
        if sensor.data_ready:
            distance = sensor.distance
            sensor.clear_interrupt()

            if distance is not None:
                bus.publish(
                    "distance_measured",
                    {
                        "source": "distance_01",
                        "timestamp": time.time(),
                        "distance_cm": distance
                    }
                )

        time.sleep(0.1)

except KeyboardInterrupt:
    print("\nExperiment stopped")

finally:
    try:
        sensor.stop_ranging()
    finally:
        recorder.close()

    print(f"Samples recorded: {recorder.sample_id}")
    print(f"Data saved to: {recorder.filepath}")