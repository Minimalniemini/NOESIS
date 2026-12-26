import unittest
import numpy as np

from noesis.processing.visual_processor import VisualProcessor


class TestVisualProcessor(unittest.TestCase):

    def setUp(self):
        self.processor = VisualProcessor()

    def process_frame(self, value, source="camera_01"):
        frame = np.full((4, 4, 3), value, dtype=np.uint8)

        return self.processor.process({
            "source": source,
            "timestamp": 1.0,
            "frame": frame
        })

    def test_first_frame(self):
        result = self.process_frame(100)

        self.assertIsNone(result["mean_change"])
        self.assertIsNone(result["max_change"])

    def test_identical_frames(self):
        self.process_frame(100)
        result = self.process_frame(100)

        self.assertEqual(result["mean_change"], 0)
        self.assertEqual(result["max_change"], 0)

    def test_increasing_values(self):
        self.process_frame(100)
        result = self.process_frame(150)

        self.assertEqual(result["mean_change"], 50)
        self.assertEqual(result["max_change"], 50)

    def test_decreasing_values(self):
        self.process_frame(150)
        result = self.process_frame(100)

        self.assertEqual(result["mean_change"], 50)
        self.assertEqual(result["max_change"], 50)

    def test_camera_isolation(self):
        self.process_frame(100, "camera_01")
        result = self.process_frame(200, "camera_02")

        self.assertIsNone(result["mean_change"])

        result_1 = self.process_frame(110, "camera_01")
        result_2 = self.process_frame(230, "camera_02")

        self.assertEqual(result_1["mean_change"], 10)
        self.assertEqual(result_2["mean_change"], 30)

    def test_frame_shape(self):
        result = self.process_frame(100)

        self.assertEqual(result["frame_shape"], (4, 4, 3))


if __name__ == "__main__":
    unittest.main()