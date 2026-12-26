import csv
import time
import unittest
import tempfile

from noesis.recording.multimodal_recorder import MultimodalRecorder


class TestMultimodalRecorder(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)

        self.recorder = MultimodalRecorder(
            directory=self.temp_dir.name
        )
        self.addCleanup(self.recorder.close)

        self.recorder.register_stream(
            "distance_01",
            ["distance_cm"]
        )

        self.recorder.register_stream(
            "camera_01",
            ["mean_change", "max_change"]
        )

    def record_distance(self, distance=25.0):
        self.recorder.record({
            "source": "distance_01",
            "timestamp": time.time(),
            "distance_cm": distance
        })

    def record_camera(self):
        self.recorder.record({
            "source": "camera_01",
            "timestamp": time.time(),
            "mean_change": 2.5,
            "max_change": 30
        })

    def read_stream(self, sensor_id):
        filepath = self.recorder.directory / f"{sensor_id}.csv"

        with filepath.open(newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))

    def test_session_directory(self):
        self.assertTrue(self.recorder.directory.is_dir())

    def test_stream_files(self):
        for sensor_id in ["distance_01", "camera_01"]:
            filepath = self.recorder.directory / f"{sensor_id}.csv"
            self.assertTrue(filepath.is_file())

    def test_recorded_values(self):
        self.record_distance(25.5)
        self.record_camera()

        distance = self.read_stream("distance_01")[0]
        camera = self.read_stream("camera_01")[0]

        self.assertEqual(float(distance["distance_cm"]), 25.5)
        self.assertEqual(float(camera["mean_change"]), 2.5)
        self.assertEqual(int(camera["max_change"]), 30)

    def test_shared_session_id(self):
        self.record_distance()
        self.record_camera()

        distance = self.read_stream("distance_01")[0]
        camera = self.read_stream("camera_01")[0]

        self.assertEqual(
            distance["Session_ID"],
            camera["Session_ID"]
        )
        self.assertEqual(
            distance["Session_ID"],
            self.recorder.session_id
        )

    def test_independent_sample_ids(self):
        self.record_distance()
        self.record_camera()
        self.record_distance()

        distance = self.read_stream("distance_01")
        camera = self.read_stream("camera_01")

        self.assertEqual(
            [row["Sample_ID"] for row in distance],
            ["1", "2"]
        )
        self.assertEqual(camera[0]["Sample_ID"], "1")

    def test_global_event_ids(self):
        self.record_distance()
        self.record_camera()
        self.record_distance()

        distance = self.read_stream("distance_01")
        camera = self.read_stream("camera_01")

        self.assertEqual(distance[0]["Event_ID"], "1")
        self.assertEqual(camera[0]["Event_ID"], "2")
        self.assertEqual(distance[1]["Event_ID"], "3")

    def test_elapsed_time(self):
        self.record_distance()
        time.sleep(0.01)
        self.record_camera()

        distance = self.read_stream("distance_01")[0]
        camera = self.read_stream("camera_01")[0]

        self.assertGreaterEqual(float(distance["Elapsed_s"]), 0)
        self.assertGreater(
            float(camera["Elapsed_s"]),
            float(distance["Elapsed_s"])
        )

    def test_duplicate_stream(self):
        with self.assertRaises(ValueError):
            self.recorder.register_stream(
                "distance_01",
                ["distance_cm"]
            )

    def test_unknown_stream(self):
        with self.assertRaises(ValueError):
            self.recorder.record({
                "source": "unknown_sensor",
                "timestamp": time.time()
            })

    def test_reserved_field(self):
        with self.assertRaises(ValueError):
            self.recorder.register_stream(
                "sensor_02",
                ["Session_ID"]
            )

    def test_duplicate_fields(self):
        with self.assertRaises(ValueError):
            self.recorder.register_stream(
                "sensor_02",
                ["value", "value"]
            )

    def test_closed_recorder(self):
        self.recorder.close()
        self.recorder.close()

        with self.assertRaises(RuntimeError):
            self.record_distance()

        with self.assertRaises(RuntimeError):
            self.recorder.register_stream(
                "sensor_02",
                ["value"]
            )


if __name__ == "__main__":
    unittest.main()