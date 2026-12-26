import csv
import math

from pathlib import Path
from datetime import datetime


class SessionIntegrityValidator:

    COMMON_FIELDS = {
        "Session_ID",
        "Sample_ID",
        "Event_ID",
        "Timestamp_UTC",
        "Elapsed_s",
        "Sensor_ID",
        "acquisition_elapsed_s",
    }

    def __init__(
        self,
        stream_schemas,
        interval_tolerance_ms=0.002,
    ):

        self.stream_schemas = {
            name: set(fields)
            for name, fields in stream_schemas.items()
        }

        self.interval_tolerance_ms = float(
            interval_tolerance_ms
        )

        if not self.stream_schemas:
            raise ValueError("No streams configured")

        if (
            not math.isfinite(self.interval_tolerance_ms)
            or self.interval_tolerance_ms < 0
        ):
            raise ValueError("Invalid interval tolerance")

    def validate(self, session_directory):

        session_directory = Path(session_directory)

        issues = []
        stream_summaries = {}
        session_ids = set()
        events = []

        def add_issue(
            code,
            stream=None,
            row=None,
            detail=None,
            severity="ERROR",
        ):

            issues.append({
                "code": code,
                "severity": severity,
                "stream": stream,
                "row": row,
                "detail": detail,
            })

        for stream, fields in self.stream_schemas.items():

            path = session_directory / f"{stream}.csv"

            summary = {
                "records": 0,
                "first_acquisition_s": None,
                "last_acquisition_s": None,
            }

            stream_summaries[stream] = summary

            if not path.is_file():

                add_issue("MISSING_STREAM", stream)
                continue

            required_fields = self.COMMON_FIELDS | fields

            previous_time = None
            previous_elapsed = None

            try:

                with path.open(
                    "r",
                    newline="",
                    encoding="utf-8",
                ) as file:

                    reader = csv.DictReader(
                        file,
                        strict=True,
                    )

                    headers = reader.fieldnames or []

                    if len(headers) != len(set(headers)):

                        add_issue(
                            "DUPLICATE_COLUMNS",
                            stream,
                        )

                        continue

                    missing = required_fields - set(headers)

                    if missing:

                        add_issue(
                            "MISSING_COLUMNS",
                            stream,
                            detail=sorted(missing),
                        )

                        continue

                    for sample_number, row in enumerate(
                        reader,
                        start=1,
                    ):

                        row_number = sample_number + 1

                        summary["records"] += 1

                        if (
                            None in row
                            or any(
                                value is None
                                for value in row.values()
                            )
                        ):

                            add_issue(
                                "INVALID_ROW_STRUCTURE",
                                stream,
                                row_number,
                            )

                            previous_time = None
                            previous_elapsed = None
                            continue

                        session_id = row["Session_ID"]

                        if not session_id.strip():

                            add_issue(
                                "EMPTY_SESSION_ID",
                                stream,
                                row_number,
                            )

                        else:
                            session_ids.add(session_id)

                        if row["Sensor_ID"] != stream:

                            add_issue(
                                "SENSOR_ID_MISMATCH",
                                stream,
                                row_number,
                                row["Sensor_ID"],
                            )

                        try:

                            sample_id = int(row["Sample_ID"])

                            if sample_id != sample_number:

                                add_issue(
                                    "INVALID_SAMPLE_SEQUENCE",
                                    stream,
                                    row_number,
                                    {
                                        "expected": sample_number,
                                        "actual": sample_id,
                                    },
                                )

                        except (TypeError, ValueError):

                            add_issue(
                                "INVALID_SAMPLE_ID",
                                stream,
                                row_number,
                            )

                        event_id = None

                        try:

                            event_id = int(row["Event_ID"])

                            if event_id < 1:
                                raise ValueError

                        except (TypeError, ValueError):

                            add_issue(
                                "INVALID_EVENT_ID",
                                stream,
                                row_number,
                            )

                            event_id = None

                        acquired = None

                        try:

                            acquired = float(
                                row["acquisition_elapsed_s"]
                            )

                            if (
                                not math.isfinite(acquired)
                                or acquired < 0
                            ):
                                raise ValueError

                        except (TypeError, ValueError):

                            add_issue(
                                "INVALID_TIMESTAMP",
                                stream,
                                row_number,
                            )

                            acquired = None

                        try:

                            timestamp = datetime.fromisoformat(
                                row["Timestamp_UTC"]
                            )

                            if (
                                timestamp.utcoffset() is None
                                or timestamp.utcoffset().total_seconds() != 0
                            ):
                                raise ValueError

                        except (TypeError, ValueError):

                            add_issue(
                                "INVALID_UTC_TIMESTAMP",
                                stream,
                                row_number,
                            )

                        try:

                            elapsed = float(row["Elapsed_s"])

                            if (
                                not math.isfinite(elapsed)
                                or elapsed < 0
                            ):
                                raise ValueError

                            if (
                                previous_elapsed is not None
                                and elapsed < previous_elapsed
                            ):

                                add_issue(
                                    "NON_MONOTONIC_ELAPSED_TIME",
                                    stream,
                                    row_number,
                                )

                            previous_elapsed = elapsed

                        except (TypeError, ValueError):

                            add_issue(
                                "INVALID_ELAPSED_TIME",
                                stream,
                                row_number,
                            )

                            previous_elapsed = None

                        if event_id is not None:

                            events.append({
                                "event_id": event_id,
                                "time": acquired,
                                "stream": stream,
                                "row": row_number,
                            })

                        if acquired is None:

                            previous_time = None
                            continue

                        if (
                            summary["first_acquisition_s"]
                            is None
                        ):

                            summary[
                                "first_acquisition_s"
                            ] = acquired

                        summary[
                            "last_acquisition_s"
                        ] = acquired

                        if (
                            previous_time is not None
                            and acquired < previous_time
                        ):

                            add_issue(
                                "NON_MONOTONIC_TIME",
                                stream,
                                row_number,
                            )

                        if "sampling_interval_ms" in fields:

                            recorded = row[
                                "sampling_interval_ms"
                            ]

                            if sample_number == 1:

                                if recorded.strip():

                                    add_issue(
                                        "UNEXPECTED_FIRST_INTERVAL",
                                        stream,
                                        row_number,
                                    )

                            elif previous_time is not None:

                                try:

                                    interval = float(recorded)

                                    if (
                                        not math.isfinite(interval)
                                        or interval < 0
                                    ):
                                        raise ValueError

                                    expected = (
                                        acquired - previous_time
                                    ) * 1000

                                    difference = abs(
                                        interval - expected
                                    )

                                    if (
                                        difference
                                        > self.interval_tolerance_ms
                                    ):

                                        add_issue(
                                            "INTERVAL_MISMATCH",
                                            stream,
                                            row_number,
                                            {
                                                "recorded_ms": interval,
                                                "expected_ms": expected,
                                                "difference_ms": difference,
                                            },
                                        )

                                except (TypeError, ValueError):

                                    add_issue(
                                        "INVALID_INTERVAL",
                                        stream,
                                        row_number,
                                    )

                        previous_time = acquired

            except (OSError, UnicodeError, csv.Error) as error:

                add_issue(
                    "STREAM_READ_ERROR",
                    stream,
                    detail=str(error),
                )

            if summary["records"] == 0:

                add_issue(
                    "EMPTY_STREAM",
                    stream,
                    severity="WARNING",
                )

        # Validate session identity.

        if len(session_ids) > 1:

            add_issue(
                "SESSION_ID_MISMATCH",
                detail=sorted(session_ids),
            )

        if not session_ids:

            add_issue("NO_SESSION_ID")

        # Validate global event sequence.

        seen_event_ids = set()

        for event in events:

            event_id = event["event_id"]

            if event_id in seen_event_ids:

                add_issue(
                    "DUPLICATE_EVENT_ID",
                    event["stream"],
                    event["row"],
                    event_id,
                )

            seen_event_ids.add(event_id)

        sorted_ids = sorted(seen_event_ids)

        previous_id = 0

        for event_id in sorted_ids:

            if event_id != previous_id + 1:

                add_issue(
                    "EVENT_SEQUENCE_GAP",
                    detail={
                        "missing_from": previous_id + 1,
                        "missing_to": event_id - 1,
                    },
                )

            previous_id = event_id

        # Validate acquisition chronology across streams.

        ordered_events = sorted(
            events,
            key=lambda event: event["event_id"],
        )

        previous_time = None

        for event in ordered_events:

            acquired = event["time"]

            if acquired is None:
                continue

            if (
                previous_time is not None
                and acquired < previous_time
            ):

                add_issue(
                    "GLOBAL_NON_MONOTONIC_TIME",
                    event["stream"],
                    event["row"],
                    event["event_id"],
                )

            previous_time = acquired

        # Determine validation status.

        errors = sum(
            issue["severity"] == "ERROR"
            for issue in issues
        )

        warnings = sum(
            issue["severity"] == "WARNING"
            for issue in issues
        )

        if errors:
            status = "INVALID"

        elif warnings:
            status = "VALID_WITH_WARNINGS"

        else:
            status = "VALID"

        return {
            "status": status,
            "session_directory": str(session_directory),
            "session_ids": sorted(session_ids),
            "streams": stream_summaries,
            "total_records": sum(
                summary["records"]
                for summary in stream_summaries.values()
            ),
            "unique_event_ids": len(seen_event_ids),
            "errors": errors,
            "warnings": warnings,
            "interval_tolerance_ms": self.interval_tolerance_ms,
            "issues": issues,
        }