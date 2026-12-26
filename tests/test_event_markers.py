import unittest

from unittest.mock import patch, MagicMock

from noesis.experimental.event_markers import EventMarkers


class TestEventMarkers(unittest.TestCase):

    def setUp(self):
        self.markers = EventMarkers()

    def test_marker_structure(self):

        marker = self.markers.create_marker(
            "EXPERIMENT_START"
        )

        self.assertEqual(set(marker), {
            "source",
            "timestamp",
            "acquired_monotonic",
            "marker",
            "origin"
        })

    def test_automatic_marker(self):

        marker = self.markers.create_marker(
            "EXPERIMENT_START"
        )

        self.assertEqual(
            marker["source"], "experiment_markers"
        )

        self.assertEqual(
            marker["marker"], "EXPERIMENT_START"
        )

        self.assertEqual(
            marker["origin"], "automatic"
        )

    def test_keyboard_mapping(self):

        expected = {
            "s": "MOVEMENT_START",
            "e": "MOVEMENT_END",
            "m": "MANUAL_MARKER",
            "q": "EXPERIMENT_STOP"
        }

        for key, marker_name in expected.items():

            with self.subTest(key=key):

                marker = self.markers.process_key(key)

                self.assertEqual(
                    marker["marker"], marker_name
                )

                self.assertEqual(
                    marker["origin"], "keyboard"
                )

    def test_uppercase_key(self):

        marker = self.markers.process_key("S")

        self.assertEqual(
            marker["marker"], "MOVEMENT_START"
        )

    def test_unknown_key(self):

        self.assertIsNone(
            self.markers.process_key("x")
        )

    def test_empty_key(self):

        self.assertIsNone(
            self.markers.process_key("")
        )

    @patch(
        "noesis.experimental.event_markers.time.monotonic",
        return_value=123.456
    )
    @patch(
        "noesis.experimental.event_markers.time.time",
        return_value=1798286400.0
    )
    def test_timestamps(self, mock_time, mock_monotonic):

        marker = self.markers.create_marker(
            "MANUAL_MARKER"
        )

        self.assertEqual(
            marker["timestamp"], 1798286400.0
        )

        self.assertEqual(
            marker["acquired_monotonic"], 123.456
        )

    def test_poll_inactive(self):

        with self.assertRaises(RuntimeError):
            self.markers.poll()

    @patch(
        "noesis.experimental.event_markers.select.select",
        return_value=([], [], [])
    )
    def test_poll_without_input(self, mock_select):

        self.markers.active = True

        self.assertIsNone(self.markers.poll())

        mock_select.assert_called_once()

        self.assertEqual(
            mock_select.call_args.args[3], 0
        )

    @patch("noesis.experimental.event_markers.sys.stdin")
    @patch("noesis.experimental.event_markers.select.select")
    def test_poll_with_input(self, mock_select, mock_stdin):

        self.markers.active = True

        mock_select.return_value = (
            [mock_stdin], [], []
        )

        mock_stdin.read.return_value = "s"

        marker = self.markers.poll()

        self.assertEqual(
            marker["marker"], "MOVEMENT_START"
        )

        mock_stdin.read.assert_called_once_with(1)

    @patch("noesis.experimental.event_markers.sys.stdin")
    def test_non_interactive_terminal(self, mock_stdin):

        mock_stdin.isatty.return_value = False

        with self.assertRaises(RuntimeError):

            with self.markers:
                pass

    @patch("noesis.experimental.event_markers.tty.setcbreak")
    @patch("noesis.experimental.event_markers.termios.tcsetattr")
    @patch("noesis.experimental.event_markers.termios.tcgetattr")
    @patch("noesis.experimental.event_markers.sys.stdin")
    def test_terminal_restoration(
        self,
        mock_stdin,
        mock_getattr,
        mock_setattr,
        mock_cbreak
    ):

        mock_stdin.isatty.return_value = True
        mock_stdin.fileno.return_value = 0

        original_settings = MagicMock()

        mock_getattr.return_value = original_settings

        with self.markers:

            self.assertTrue(self.markers.active)

            mock_cbreak.assert_called_once_with(0)

        self.assertFalse(self.markers.active)

        mock_setattr.assert_called_once()

        self.assertEqual(
            mock_setattr.call_args.args[2],
            original_settings
        )

    @patch("noesis.experimental.event_markers.tty.setcbreak")
    @patch("noesis.experimental.event_markers.termios.tcsetattr")
    @patch("noesis.experimental.event_markers.termios.tcgetattr")
    @patch("noesis.experimental.event_markers.sys.stdin")
    def test_terminal_restoration_after_exception(
        self,
        mock_stdin,
        mock_getattr,
        mock_setattr,
        mock_cbreak
    ):

        mock_stdin.isatty.return_value = True
        mock_stdin.fileno.return_value = 0

        mock_getattr.return_value = MagicMock()

        with self.assertRaises(ValueError):

            with self.markers:
                raise ValueError("Simulated error")

        self.assertFalse(self.markers.active)

        mock_setattr.assert_called_once()


if __name__ == "__main__":
    unittest.main()