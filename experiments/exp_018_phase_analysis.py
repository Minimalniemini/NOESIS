import csv
import json
from pathlib import Path

from noesis.analysis.phase_analyzer import PhaseAnalyzer
from noesis.experimental.phase_validator import (
    ExperimentalPhaseValidator,
)
from noesis.validation.session_integrity import (
    SessionIntegrityValidator,
)
from experiments.exp_017_session_integrity import (
    MARKER_SCHEMA,
)


DATA_DIR = Path("data/processed")

SESSIONS = {
    "Trial 01": (
        "session_20261226_163535_535b2970",
        1918,
    ),
    "Trial 02": (
        "session_20261226_164240_90e213ae",
        709,
    ),
    "Trial 03": (
        "session_20261226_164459_76f504b9",
        70,
    ),
}

STREAM_METRICS = {
    "distance_01": [
        "distance_cm",
        "filtered_cm",
        "sampling_interval_ms",
    ],
    "camera_01": [
        "mean_change",
        "max_change",
        "sampling_interval_ms",
    ],
    "system_01": [
        "system_cpu_pct",
        "process_cpu_pct",
        "process_cpu_normalised_pct",
        "system_ram_pct",
        "system_ram_available_mib",
        "process_ram_mib",
        "cpu_temperature_c",
        "sampling_interval_ms",
    ],
}


def load_csv(path):

    with path.open(
        "r",
        newline="",
        encoding="utf-8",
    ) as file:

        reader = csv.DictReader(file)

        return list(reader), reader.fieldnames


def save_csv(path, records, fields=None):

    if fields is None:

        fields = list(dict.fromkeys(
            key
            for record in records
            for key in record
        ))

    with path.open(
        "w",
        newline="",
        encoding="utf-8",
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fields,
        )

        writer.writeheader()
        writer.writerows(records)


def save_json(path, data):

    with path.open(
        "w",
        encoding="utf-8",
    ) as file:

        json.dump(
            data,
            file,
            indent=4,
            allow_nan=False,
        )


def analyse_session(trial, session_name, expected):

    session_dir = DATA_DIR / session_name

    print("\n" + "=" * 70)
    print(trial)
    print("=" * 70)

    integrity_validator = SessionIntegrityValidator(
        stream_schemas=MARKER_SCHEMA,
        interval_tolerance_ms=0.002,
    )

    integrity = integrity_validator.validate(
        session_dir
    )

    print(
        f"Session integrity: "
        f"{integrity['status']}"
    )

    if (
        integrity["status"] != "VALID"
        or integrity["total_records"] != expected
    ):

        raise RuntimeError(
            f"Session integrity check failed: "
            f"{session_name}"
        )

    markers, _ = load_csv(
        session_dir / "experiment_markers.csv"
    )

    phase_validator = ExperimentalPhaseValidator()

    validation = phase_validator.validate(markers)

    print(
        f"Phase validation: "
        f"{validation['status']}"
    )

    print(
        f"Termination: "
        f"{validation['termination']}"
    )

    if validation["status"] == "INVALID":

        raise RuntimeError(
            "Experimental phase validation failed"
        )

    phases = validation["phases"]

    analyzer = PhaseAnalyzer(phases)

    phase_lookup = {
        str(phase["phase_id"]): phase
        for phase in phases
    }

    output_dir = session_dir / "exp_018_analysis"

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    report = {
        "trial": trial,
        "session": session_name,
        "session_integrity": integrity["status"],
        "phase_validation": validation["status"],
        "termination": validation["termination"],
        "validation_issues": validation["issues"],
        "experimental_phases": phases,
        "streams": {},
    }

    phase_summary_rows = []
    metric_rows = []

    for stream, fields in STREAM_METRICS.items():

        records, original_fields = load_csv(
            session_dir / f"{stream}.csv"
        )

        annotated = analyzer.assign_records(
            records
        )

        summary = analyzer.summarize_phases(
            records,
            fields,
        )

        report["streams"][stream] = summary

        save_csv(
            output_dir / f"{stream}_annotated.csv",
            annotated,
            original_fields + [
                "phase_id",
                "phase_state",
            ],
        )

        print(f"\nStream: {stream}")
        print(f"Total records: {len(records)}")
        print(
            f"Assigned: "
            f"{summary['assigned_records']}"
        )
        print(
            f"Unassigned: "
            f"{summary['unassigned_records']}"
        )

        for result in summary["phases"]:

            phase = phase_lookup[
                str(result["phase_id"])
            ]

            metadata = {
                "stream": stream,
                "phase_id": phase["phase_id"],
                "phase_state": phase["state"],
                "start_s": phase["start_s"],
                "end_s": phase["end_s"],
                "duration_s": phase["duration_s"],
            }

            phase_summary_rows.append({
                **metadata,
                "record_count": result["record_count"],
                "records_per_second": (
                    result["records_per_second"]
                ),
            })

            print(
                f"Phase {phase['phase_id']:02d} | "
                f"{phase['state']:<10} | "
                f"{result['record_count']:>5} records"
            )

            for metric, statistics in (
                result["metrics"].items()
            ):

                metric_rows.append({
                    **metadata,
                    "metric": metric,
                    **statistics,
                })

    save_csv(
        output_dir / "phase_summary.csv",
        phase_summary_rows,
    )

    save_csv(
        output_dir / "phase_metrics.csv",
        metric_rows,
    )

    save_json(
        output_dir / "analysis_report.json",
        report,
    )

    print(f"\nResults saved to: {output_dir}")


def main():

    print(
        "EXP-018 — Phase-Based Multimodal Analysis"
    )

    for trial, configuration in SESSIONS.items():

        session_name, expected = configuration

        analyse_session(
            trial,
            session_name,
            expected,
        )


if __name__ == "__main__":

    main()