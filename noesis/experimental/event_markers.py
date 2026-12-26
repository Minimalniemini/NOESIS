import sys
import time
import select
import termios
import tty


class EventMarkers:

    KEY_MAP = {
        "s": "MOVEMENT_START",
        "e": "MOVEMENT_END",
        "m": "MANUAL_MARKER",
        "q": "EXPERIMENT_STOP"
    }

    def __init__(self):
        self.original_settings = None
        self.fd = None
        self.active = False

    def __enter__(self):

        if not sys.stdin.isatty():
            raise RuntimeError(
                "Event markers require an interactive terminal"
            )

        self.fd = sys.stdin.fileno()

        self.original_settings = termios.tcgetattr(
            self.fd
        )

        tty.setcbreak(self.fd)

        self.active = True

        return self

    def __exit__(self, exc_type, exc_value, traceback):

        self.close()

    def close(self):

        if self.active:

            try:
                termios.tcsetattr(
                    self.fd,
                    termios.TCSADRAIN,
                    self.original_settings
                )

            finally:
                self.active = False

    def create_marker(self, marker, origin="automatic"):

        return {
            "source": "experiment_markers",
            "timestamp": time.time(),
            "acquired_monotonic": time.monotonic(),
            "marker": marker,
            "origin": origin
        }

    def process_key(self, key):

        marker = self.KEY_MAP.get(key.lower())

        if marker is None:
            return None

        return self.create_marker(
            marker,
            origin="keyboard"
        )

    def poll(self):

        if not self.active:
            raise RuntimeError(
                "Event marker input is not active"
            )

        readable, _, _ = select.select(
            [sys.stdin],
            [],
            [],
            0
        )

        if not readable:
            return None

        key = sys.stdin.read(1)

        return self.process_key(key)
