import math
import statistics


class PhaseAnalyzer:

    VALID_STATES = {
        "STATIC",
        "DYNAMIC",
        "UNCERTAIN",
    }

    def __init__(self, phases):

        self.phases = [
            dict(phase) for phase in phases
        ]

        self.validate_phases()

    def validate_phases(self):

        if not self.phases:
            raise ValueError("No experimental phases")

        previous_end = None
        phase_ids = set()

        for phase in self.phases:

            phase_id = phase["phase_id"]
            state = phase["state"]

            start = float(phase["start_s"])
            end = float(phase["end_s"])

            if phase_id in phase_ids:
                raise ValueError("Duplicate phase ID")

            phase_ids.add(phase_id)

            if state not in self.VALID_STATES:
                raise ValueError("Invalid phase state")

            if (
                not math.isfinite(start)
                or not math.isfinite(end)
                or start < 0
                or end <= start
            ):
                raise ValueError("Invalid phase boundaries")

            if (
                previous_end is not None
                and start < previous_end
            ):
                raise ValueError("Overlapping phases")

            phase["start_s"] = start
            phase["end_s"] = end
            phase["duration_s"] = end - start

            previous_end = end

    def find_phase(self, timestamp):

        timestamp = float(timestamp)

        if not math.isfinite(timestamp):
            raise ValueError("Invalid timestamp")

        for index, phase in enumerate(self.phases):

            start = phase["start_s"]
            end = phase["end_s"]

            is_last = index == len(self.phases) - 1

            if start <= timestamp < end:
                return phase

            if is_last and timestamp == end:
                return phase

        return None

    def assign_records(self, records):

        assigned = []

        for record in records:

            result = dict(record)

            timestamp = float(
                record["acquisition_elapsed_s"]
            )

            phase = self.find_phase(timestamp)

            if phase is None:

                result["phase_id"] = None
                result["phase_state"] = "UNASSIGNED"

            else:

                result["phase_id"] = phase["phase_id"]
                result["phase_state"] = phase["state"]

            assigned.append(result)

        return assigned

    @staticmethod
    def describe(values):

        valid = []
        missing = 0
        invalid = 0

        for value in values:

            if value is None or (
                isinstance(value, str)
                and not value.strip()
            ):

                missing += 1
                continue

            try:

                number = float(value)

                if not math.isfinite(number):
                    raise ValueError

                valid.append(number)

            except (TypeError, ValueError):

                invalid += 1

        result = {
            "total_count": len(valid) + missing + invalid,
            "valid_count": len(valid),
            "missing_count": missing,
            "invalid_count": invalid,
            "mean": None,
            "median": None,
            "std": None,
            "min": None,
            "max": None,
            "range": None,
        }

        if not valid:
            return result

        minimum = min(valid)
        maximum = max(valid)

        result.update({
            "mean": statistics.mean(valid),
            "median": statistics.median(valid),
            "std": statistics.pstdev(valid),
            "min": minimum,
            "max": maximum,
            "range": maximum - minimum,
        })

        return result

    def summarize_phases(self, records, fields):

        fields = list(fields)

        assigned = self.assign_records(records)

        summaries = []

        for phase in self.phases:

            phase_records = [
                record for record in assigned
                if record["phase_id"] == phase["phase_id"]
            ]

            summary = {
                "phase_id": phase["phase_id"],
                "state": phase["state"],
                "start_s": phase["start_s"],
                "end_s": phase["end_s"],
                "duration_s": phase["duration_s"],
                "record_count": len(phase_records),
                "records_per_second": (
                    len(phase_records)
                    / phase["duration_s"]
                ),
                "metrics": {},
            }

            for field in fields:

                values = [
                    record[field]
                    for record in phase_records
                ]

                summary["metrics"][field] = (
                    self.describe(values)
                )

            summaries.append(summary)

        unassigned_count = sum(
            record["phase_state"] == "UNASSIGNED"
            for record in assigned
        )

        return {
            "total_records": len(assigned),
            "assigned_records": (
                len(assigned) - unassigned_count
            ),
            "unassigned_records": unassigned_count,
            "phases": summaries,
        }