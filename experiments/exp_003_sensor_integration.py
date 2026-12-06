import time
import board
import adafruit_vl53l1x

from noesis.core.event_bus import EventBus


bus = EventBus()

i2c = board.I2C()
sensor = adafruit_vl53l1x.VL53L1X(i2c)


def log_distance(data):
    print(
        f"[LOGGER] {data['source']}: "
        f"{data['distance_cm']} cm"
    )


def detect_obstacle(data):
    distance = data["distance_cm"]

    if distance < 20:
        print("[PERCEPTION] Obstacle nearby")
    else:
        print("[PERCEPTION] Path clear")


bus.subscribe("distance_measured", log_distance)
bus.subscribe("distance_measured", detect_obstacle)


sensor.start_ranging()

print("NOESIS - Sensor integration active")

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