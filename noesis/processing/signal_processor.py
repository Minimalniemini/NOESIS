from collections import deque
from statistics import mean


class SignalProcessor:

    def __init__(
        self,
        window_size=5,
        obstacle_threshold=20.0,
        clear_threshold=22.0
    ):
        if window_size < 1:
            raise ValueError("Window size must be positive")

        if clear_threshold <= obstacle_threshold:
            raise ValueError("Invalid thresholds")

        self.window_size = window_size
        self.obstacle_threshold = obstacle_threshold
        self.clear_threshold = clear_threshold

        self.histories = {}
        self.states = {}

    def process(self, data):
        source = data["source"]
        distance = data["distance_cm"]

        if source not in self.histories:
            self.histories[source] = deque(
                maxlen=self.window_size
            )
            self.states[source] = "UNKNOWN"

        history = self.histories[source]
        history.append(distance)

        filtered_distance = mean(history)

        baseline_state = (
            "OBSTACLE"
            if distance < self.obstacle_threshold
            else "CLEAR"
        )

        average_state = (
            "OBSTACLE"
            if filtered_distance < self.obstacle_threshold
            else "CLEAR"
        )

        if distance < self.obstacle_threshold:
            self.states[source] = "OBSTACLE"

        elif distance > self.clear_threshold:
            self.states[source] = "CLEAR"

        return {
            **data,
            "filtered_cm": filtered_distance,
            "baseline_state": baseline_state,
            "average_state": average_state,
            "hysteresis_state": self.states[source],
            "window_samples": len(history)
        }