from noesis.core.event_bus import EventBus
import time


bus = EventBus()


def log_distance(data):
    print(f"[LOGGER] Distance: {data['distance_cm']} cm")


def detect_obstacle(data):
    distance = data["distance_cm"]

    if distance < 20:
        print("[PERCEPTION] Obstacle nearby")
    else:
        print("[PERCEPTION] Path clear")


bus.subscribe("distance_measured", log_distance)
bus.subscribe("distance_measured", detect_obstacle)


measurements = [100, 70, 40, 15, 8]

for distance in measurements:

    bus.publish(
        "distance_measured",
        {"distance_cm": distance}
    )

    time.sleep(1)