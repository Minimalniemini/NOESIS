import csv
import json
from pathlib import Path

from noesis.experimental.phase_validator import (
    ExperimentalPhaseValidator,
)


DATA_DIR = Path("data/processed")

SESSIONS = {
    "Trial 01": "session_20261226_163535_535b2970",
    "Trial 02": "session_20261226_164240_90e213ae",
    "Trial 03": "session_20261226_164459_76f504b9",
}

PHASE_FIELDS = [
    "phase_id",
    "state",
    "start_s",
    "end_s",
    "duration_s",
]


def load_markers(session_dir):

    path = session_dir / "experiment_markers.csv"

    with path.open(
        "r", newline="", encoding="utf-8"
    ) as file:

        return list(csv.DictReader(file))


def save_results(session_dir, result):

    output_dir = session_dir / "exp_016_analysis"

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    phases_path = output_dir / "experimental_phases.csv"

    with phases_path.open(
        "w", newline="", encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=PHASE_FIELDS,
        )

        writer.writeheader()
        writer.writerows(result["phases"])

    report_path = output_dir / "validation_report.json"

    with report_path.open(
        "w", encoding="utf-8"
    ) as file:

        json.dump(result, file, indent=4)

    return output_dir


def print_results(trial, markers, result):

    print("\n" + "=" * 65)
    print(trial)
    print("=" * 65)

    print(f"Markers: {len(markers)}")
    print(f"Status: {result['status']}")
    print(f"Termination: {result['termination']}")

    print("\nExperimental phases")

    print(
        f"{'ID':<5}"
        f"{'State':<15}"
        f"{'Start (s)':>12}"
        f"{'End (s)':>12}"
        f"{'Duration (s)':>15}"
    )

    for phase in result["phases"]:

        print(
            f"{phase['phase_id']:<5}"
            f"{phase['state']:<15}"
            f"{phase['start_s']:>12.3f}"
            f"{phase['end_s']:>12.3f}"
            f"{phase['duration_s']:>15.3f}"
        )

    print("\nPhase duration summary")

    total_duration = sum(
        phase["duration_s"]
        for phase in result["phases"]
    )

    for state in ["STATIC", "DYNAMIC", "UNCERTAIN"]:

        duration = sum(
            phase["duration_s"]
            for phase in result["phases"]
            if phase["state"] == state
        )

        percentage = (
            duration / total_duration * 100
            if total_duration > 0
            else 0
        )

        print(
            f"{state:<12}: "
            f"{duration:>8.3f} s "
            f"({percentage:>6.2f}%)"
        )

    print(f"Total: {total_duration:.3f} s")

    print("\nValidation issues")

    if not result["issues"]:
        print("None")

    else:

        for issue in result["issues"]:

            print(
                f"{issue['code']} | "
                f"Timestamp: {issue.get('timestamp')}"
            )


def main():

    validator = ExperimentalPhaseValidator()

    print("EXP-016 — Experimental Phase Validation")

    for trial, session_name in SESSIONS.items():

        session_dir = DATA_DIR / session_name

        markers = load_markers(session_dir)

        result = validator.validate(markers)

        print_results(trial, markers, result)

        output_dir = save_results(
            session_dir,
            result,
        )

        print(f"\nResults saved to: {output_dir}")


if __name__ == "__main__":
    main()