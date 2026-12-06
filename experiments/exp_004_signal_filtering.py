import time
import board
import adafruit_vl53l1x

from collections import deque
from statistics import mean
from noesis.core.event_bus import EventBus


bus = EventBus()

i2c = board.I2C()
sensor = adafruit_vl53l1x.VL53L1X(i2c)

history = deque(maxlen=5)
previous_state = "UNKNOWN"


def baseline(data):
    distance = data["distance_cm"]

    state = "OBSTACLE" if distance < 20 else "CLEAR"

    print(f"[BASELINE] {distance:.2f} cm | {state}")


def moving_average(data):
    history.append(data["distance_cm"])

    filtered_distance = mean(history)

    state = "OBSTACLE" if filtered_distance < 20 else "CLEAR"

    print(f"[AVERAGE]  {filtered_distance:.2f} cm | {state}")


def hysteresis(data):
    global previous_state

    distance = data["distance_cm"]

    if distance < 20:
        previous_state = "OBSTACLE"

    elif distance > 22:
        previous_state = "CLEAR"

    print(f"[HYSTERESIS] {previous_state}")
    print("-" * 45)


bus.subscribe("distance_measured", baseline)
bus.subscribe("distance_measured", moving_average)
bus.subscribe("distance_measured", hysteresis)


sensor.start_ranging()

print("NOESIS - Signal filtering experiment")

try:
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
    print("Experiment stopped")

finally:
    sensor.stop_ranging()