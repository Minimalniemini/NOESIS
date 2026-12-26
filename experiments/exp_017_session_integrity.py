import json
from pathlib import Path

from noesis.validation.session_integrity import (
    SessionIntegrityValidator,
)


DATA_DIR = Path("data/processed")

DISTANCE_FIELDS = [
    "distance_cm",
    "filtered_cm",
    "baseline_state",
    "average_state",
    "hysteresis_state",
    "window_samples",
    "sampling_interval_ms",
]

CAMERA_FIELDS = [
    "frame_shape",
    "mean_change",
    "max_change",
    "sampling_interval_ms",
]

SYSTEM_FIELDS = [
    "system_cpu_pct",
    "process_cpu_pct",
    "process_cpu_normalised_pct",
    "system_ram_pct",
    "system_ram_available_mib",
    "process_ram_mib",
    "cpu_temperature_c",
    "sampling_interval_ms",
]

MARKER_FIELDS = [
    "marker",
    "origin",
]

BASE_SCHEMA = {
    "distance_01": DISTANCE_FIELDS,
    "camera_01": CAMERA_FIELDS,
    "system_01": SYSTEM_FIELDS,
}

MARKER_SCHEMA = {
    **BASE_SCHEMA,
    "experiment_markers": MARKER_FIELDS,
}

SESSIONS = [
    {
        "name": "EXP-013 — Trial 02",
        "directory": "session_20261226_153514_54ce9744",
        "schema": BASE_SCHEMA,
        "expected_records": 1912,
    },
    {
        "name": "EXP-015 — Trial 01",
        "directory": "session_20261226_163535_535b2970",
        "schema": MARKER_SCHEMA,
        "expected_records": 1918,
    },
    {
        "name": "EXP-015 — Trial 02",
        "directory": "session_20261226_164240_90e213ae",
        "schema": MARKER_SCHEMA,
        "expected_records": 709,
    },
    {
        "name": "EXP-015 — Trial 03",
        "directory": "session_20261226_164459_76f504b9",
        "schema": MARKER_SCHEMA,
        "expected_records": 70,
    },
]


def print_results(name, result):

    print("\n" + "=" * 70)
    print(name)
    print("=" * 70)

    print(f"Status: {result['status']}")
    print(f"Errors: {result['errors']}")
    print(f"Warnings: {result['warnings']}")

    print("\nSession IDs:")

    for session_id in result["session_ids"]:
        print(session_id)

    print("\nStream summary")

    print(
        f"{'Stream':<24}"
        f"{'Records':>10}"
        f"{'First (s)':>15}"
        f"{'Last (s)':>15}"
    )

    for stream, summary in result["streams"].items():

        first = summary["first_acquisition_s"]
        last = summary["last_acquisition_s"]

        first_text = (
            f"{first:.6f}"
            if first is not None else "N/A"
        )

        last_text = (
            f"{last:.6f}"
            if last is not None else "N/A"
        )

        print(
            f"{stream:<24}"
            f"{summary['records']:>10}"
            f"{first_text:>15}"
            f"{last_text:>15}"
        )

    print(f"\nTotal records: {result['total_records']}")
    print(f"Unique Event IDs: {result['unique_event_ids']}")

    print(
        "Expected records: "
        f"{result['expected_records']}"
    )

    print(
        "Interval tolerance: "
        f"{result['interval_tolerance_ms']} ms"
    )

    print("\nValidation issues")

    if not result["issues"]:

        print("None")

    else:

        for issue in result["issues"]:

            print(
                f"[{issue['severity']}] "
                f"{issue['code']} | "
                f"Stream: {issue['stream']} | "
                f"Row: {issue['row']} | "
                f"Detail: {issue['detail']}"
            )


def save_report(session_dir, result):

    output_dir = session_dir / "exp_017_analysis"

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    path = output_dir / "integrity_report.json"

    with path.open("w", encoding="utf-8") as file:

        json.dump(
            result,
            file,
            indent=4,
        )

    return path


def main():

    print("EXP-017 — Session Integrity Validation")

    results = []

    for session in SESSIONS:

        session_dir = DATA_DIR / session["directory"]

        validator = SessionIntegrityValidator(
            stream_schemas=session["schema"],
            interval_tolerance_ms=0.002,
        )

        result = validator.validate(session_dir)

        expected = session["expected_records"]

        result["expected_records"] = expected

        if result["total_records"] != expected:

            result["issues"].append({
                "code": "RECORD_COUNT_MISMATCH",
                "severity": "ERROR",
                "stream": None,
                "row": None,
                "detail": {
                    "expected": expected,
                    "actual": result["total_records"],
                },
            })

            result["errors"] += 1
            result["status"] = "INVALID"

        print_results(session["name"], result)

        if session_dir.is_dir():

            path = save_report(session_dir, result)

            print(f"\nReport saved to: {path}")

        results.append(result)

    print("\n" + "=" * 70)
    print("OVERALL SUMMARY")
    print("=" * 70)

    print(f"Sessions validated: {len(results)}")

    for status in [
        "VALID",
        "VALID_WITH_WARNINGS",
        "INVALID",
    ]:

        count = sum(
            result["status"] == status
            for result in results
        )

        print(f"{status}: {count}")

    total_records = sum(
        result["total_records"]
        for result in results
    )

    print(f"Total records examined: {total_records}")

    print(
        "Total errors: "
        f"{sum(r['errors'] for r in results)}"
    )

    print(
        "Total warnings: "
        f"{sum(r['warnings'] for r in results)}"
    )


if __name__ == "__main__":
    main()