import math


class ExperimentalPhaseValidator:

    VALID_MARKERS = {
        "EXPERIMENT_START",
        "EXPERIMENT_END",
        "EXPERIMENT_STOP",
        "EXPERIMENT_INTERRUPTED",
        "MOVEMENT_START",
        "MOVEMENT_END",
        "MANUAL_MARKER",
    }

    def validate(self, markers):

        markers = [dict(marker) for marker in markers]

        phases = []
        issues = []

        if not markers:
            return {
                "status": "INVALID",
                "phases": [],
                "issues": [
                    {"code": "EMPTY_SEQUENCE"}
                ],
                "termination": None,
            }

        def add_issue(code, timestamp=None):
            issues.append({
                "code": code,
                "timestamp": timestamp,
            })

        def add_phase(state, start, end):

            if end > start:
                phases.append({
                    "phase_id": len(phases) + 1,
                    "state": state,
                    "start_s": start,
                    "end_s": end,
                    "duration_s": end - start,
                })

        # Validate marker structure and chronology.

        previous_time = None

        for marker in markers:

            try:
                timestamp = float(
                    marker["acquisition_elapsed_s"]
                )

                name = marker["marker"]

            except (KeyError, TypeError, ValueError):
                add_issue("INVALID_MARKER_STRUCTURE")
                continue

            if not math.isfinite(timestamp) or timestamp < 0:
                add_issue("INVALID_TIMESTAMP")
                continue

            if name not in self.VALID_MARKERS:
                add_issue("UNKNOWN_MARKER", timestamp)

            if (
                previous_time is not None
                and timestamp < previous_time
            ):
                add_issue(
                    "NON_MONOTONIC_TIMESTAMP",
                    timestamp,
                )

            previous_time = timestamp

        if issues:
            return {
                "status": "INVALID",
                "phases": [],
                "issues": issues,
                "termination": None,
            }

        if markers[0]["marker"] != "EXPERIMENT_START":
            add_issue("MISSING_INITIAL_START")

        if markers[-1]["marker"] != "EXPERIMENT_END":
            add_issue("MISSING_FINAL_END")

        if issues:
            return {
                "status": "INVALID",
                "phases": [],
                "issues": issues,
                "termination": None,
            }

        # Initialise experimental state.

        state = "STATIC"

        phase_start = float(
            markers[0]["acquisition_elapsed_s"]
        )

        termination = "AUTOMATIC"

        termination_seen = False

        # Interpret the annotation sequence.

        for index, marker in enumerate(
            markers[1:], start=1
        ):

            name = marker["marker"]

            timestamp = float(
                marker["acquisition_elapsed_s"]
            )

            if (
                termination_seen
                and name != "EXPERIMENT_END"
            ):
                add_issue(
                    "MARKER_AFTER_TERMINATION",
                    timestamp,
                )
                state = "UNCERTAIN"
                continue

            if name == "MANUAL_MARKER":
                continue

            if name == "EXPERIMENT_START":

                add_issue(
                    "DUPLICATE_EXPERIMENT_START",
                    timestamp,
                )

                state = "UNCERTAIN"

            elif name == "MOVEMENT_START":

                if state == "STATIC":

                    add_phase(
                        "STATIC",
                        phase_start,
                        timestamp,
                    )

                    state = "DYNAMIC"
                    phase_start = timestamp

                elif state == "DYNAMIC":

                    add_issue(
                        "DUPLICATE_MOVEMENT_START",
                        timestamp,
                    )

                    state = "UNCERTAIN"

                else:

                    add_phase(
                        "UNCERTAIN",
                        phase_start,
                        timestamp,
                    )

                    state = "DYNAMIC"
                    phase_start = timestamp

            elif name == "MOVEMENT_END":

                if state == "DYNAMIC":

                    add_phase(
                        "DYNAMIC",
                        phase_start,
                        timestamp,
                    )

                elif state == "STATIC":

                    add_issue(
                        "UNMATCHED_MOVEMENT_END",
                        timestamp,
                    )

                    add_phase(
                        "UNCERTAIN",
                        phase_start,
                        timestamp,
                    )

                else:

                    add_phase(
                        "UNCERTAIN",
                        phase_start,
                        timestamp,
                    )

                state = "STATIC"
                phase_start = timestamp

            elif name == "EXPERIMENT_STOP":

                termination = "CONTROLLED_STOP"
                termination_seen = True

            elif name == "EXPERIMENT_INTERRUPTED":

                termination = "INTERRUPTED"
                termination_seen = True

            elif name == "EXPERIMENT_END":

                if index != len(markers) - 1:

                    add_issue(
                        "PREMATURE_EXPERIMENT_END",
                        timestamp,
                    )

                    state = "UNCERTAIN"
                    continue

                if state == "DYNAMIC":

                    add_issue(
                        "UNCLOSED_MOVEMENT_PHASE",
                        timestamp,
                    )

                    state = "UNCERTAIN"

                add_phase(
                    state,
                    phase_start,
                    timestamp,
                )

        return {
            "status": (
                "VALID_WITH_WARNINGS"
                if issues
                else "VALID"
            ),
            "phases": phases,
            "issues": issues,
            "termination": termination,
        }