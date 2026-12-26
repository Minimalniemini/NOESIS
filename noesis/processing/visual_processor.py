import numpy as np


class VisualProcessor:

    def __init__(self):
        self.previous_frames = {}

    def process(self, data):

        source = data["source"]
        frame = data["frame"].astype(np.int16)

        previous_frame = self.previous_frames.get(source)

        mean_change = None
        max_change = None

        if previous_frame is not None:

            difference = np.abs(frame - previous_frame)

            mean_change = float(difference.mean())
            max_change = int(difference.max())

        self.previous_frames[source] = frame

        return {
            "source": source,
            "timestamp": data["timestamp"],
            "frame_shape": frame.shape,
            "mean_change": mean_change,
            "max_change": max_change
        }