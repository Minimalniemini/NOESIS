import csv
import numpy as np

from pathlib import Path
from scipy.stats import pearsonr, spearmanr


SESSION_DIR = Path(
    "data/processed/session_20261226_153514_54ce9744"
)

MAX_LAG_SECONDS = 2.0
RESAMPLE_INTERVAL = 0.2


def load_stream(filename):

    with (SESSION_DIR / filename).open(
        newline="", encoding="utf-8"
    ) as file:

        return list(csv.DictReader(file))


def validate_stream(rows):

    if not rows:
        raise ValueError("Empty stream")

    session_ids = {row["Session_ID"] for row in rows}

    if len(session_ids) != 1:
        raise ValueError("Multiple session IDs")

    sample_ids = [
        int(row["Sample_ID"]) for row in rows
    ]

    if sample_ids != list(range(1, len(rows) + 1)):
        raise ValueError("Invalid sample numbering")

    timestamps = np.array([
        float(row["acquisition_elapsed_s"])
        for row in rows
    ])

    if not np.all(np.isfinite(timestamps)):
        raise ValueError("Invalid timestamps")

    if np.any(np.diff(timestamps) <= 0):
        raise ValueError("Non-increasing timestamps")

    return session_ids.pop()


def calculate_correlations(x, y):

    if len(x) < 3:
        return np.nan, np.nan

    if np.std(x) == 0 or np.std(y) == 0:
        return np.nan, np.nan

    pearson = pearsonr(x, y).statistic
    spearman = spearmanr(x, y).statistic

    return float(pearson), float(spearman)


def calculate_lag_correlations(x, y):

    max_lag = round(
        MAX_LAG_SECONDS / RESAMPLE_INTERVAL
    )

    results = []

    for lag in range(-max_lag, max_lag + 1):

        if lag < 0:
            a = x[-lag:]
            b = y[:lag]

        elif lag > 0:
            a = x[:-lag]
            b = y[lag:]

        else:
            a = x
            b = y

        pearson, spearman = calculate_correlations(a, b)

        results.append({
            "lag_samples": lag,
            "lag_seconds": round(
                lag * RESAMPLE_INTERVAL, 4
            ),
            "pearson_r": pearson,
            "spearman_r": spearman,
            "paired_samples": len(a)
        })

    return results


distance_rows = load_stream("distance_01.csv")
camera_rows = load_stream("camera_01.csv")
system_rows = load_stream("system_01.csv")

session_ids = {
    validate_stream(distance_rows),
    validate_stream(camera_rows),
    validate_stream(system_rows)
}

if len(session_ids) != 1:
    raise ValueError("Session ID mismatch")

session_id = session_ids.pop()

event_ids = sorted(
    int(row["Event_ID"])
    for rows in [
        distance_rows,
        camera_rows,
        system_rows
    ]
    for row in rows
)

if event_ids != list(range(1, len(event_ids) + 1)):
    raise ValueError("Invalid global event numbering")


distance_time = np.array([
    float(row["acquisition_elapsed_s"])
    for row in distance_rows
])

distance = np.array([
    float(row["distance_cm"])
    for row in distance_rows
])

if not np.all(np.isfinite(distance)):
    raise ValueError("Invalid distance values")

camera_time = np.array([
    float(row["acquisition_elapsed_s"])
    for row in camera_rows
])

visual_change = np.array([
    float(row["mean_change"])
    if row["mean_change"] != ""
    else np.nan
    for row in camera_rows
])


# Align distance changes with camera frame intervals

aligned_time = []
aligned_distance_change = []
aligned_visual_change = []

for i in range(1, len(camera_time)):

    start = camera_time[i - 1]
    end = camera_time[i]

    if not np.isfinite(visual_change[i]):
        continue

    if start < distance_time[0]:
        continue

    if end > distance_time[-1]:
        continue

    inside = (
        (distance_time > start)
        & (distance_time < end)
    )

    interval_time = np.concatenate([
        [start],
        distance_time[inside],
        [end]
    ])

    interval_distance = np.interp(
        interval_time,
        distance_time,
        distance
    )

    total_change = np.sum(
        np.abs(np.diff(interval_distance))
    )

    change_rate = total_change / (end - start)

    aligned_time.append(end)
    aligned_distance_change.append(change_rate)
    aligned_visual_change.append(visual_change[i])


aligned_time = np.array(aligned_time)

aligned_distance_change = np.array(
    aligned_distance_change
)

aligned_visual_change = np.array(
    aligned_visual_change
)

if len(aligned_time) < 3:
    raise ValueError("Insufficient aligned samples")


# Correlation at observed camera intervals

pearson, spearman = calculate_correlations(
    aligned_distance_change,
    aligned_visual_change
)


# Resample both signals onto a uniform time grid

uniform_time = np.arange(
    aligned_time[0],
    aligned_time[-1],
    RESAMPLE_INTERVAL
)

uniform_distance = np.interp(
    uniform_time,
    aligned_time,
    aligned_distance_change
)

uniform_visual = np.interp(
    uniform_time,
    aligned_time,
    aligned_visual_change
)


# Evaluate correlations at different temporal offsets

lag_results = calculate_lag_correlations(
    uniform_distance,
    uniform_visual
)

valid_results = [
    row for row in lag_results
    if np.isfinite(row["pearson_r"])
]

if not valid_results:
    raise ValueError("No valid lag correlations")

best_positive = max(
    valid_results,
    key=lambda row: row["pearson_r"]
)

strongest_absolute = max(
    valid_results,
    key=lambda row: abs(row["pearson_r"])
)


# Save analysis results

output_dir = SESSION_DIR / "exp_014_analysis"
output_dir.mkdir(exist_ok=True)

with (output_dir / "aligned_signals.csv").open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Acquisition_elapsed_s",
        "Distance_change_cm_s",
        "Visual_mean_change"
    ])

    writer.writerows(zip(
        aligned_time,
        aligned_distance_change,
        aligned_visual_change
    ))


with (output_dir / "resampled_signals.csv").open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.writer(file)

    writer.writerow([
        "Time_s",
        "Distance_change_cm_s",
        "Visual_mean_change"
    ])

    writer.writerows(zip(
        uniform_time,
        uniform_distance,
        uniform_visual
    ))


with (output_dir / "lag_correlations.csv").open(
    "w", newline="", encoding="utf-8"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=[
            "lag_samples",
            "lag_seconds",
            "pearson_r",
            "spearman_r",
            "paired_samples"
        ]
    )

    writer.writeheader()
    writer.writerows(lag_results)


# Report results

print("NOESIS - Temporal Cross-modal Correlation")
print(f"Session ID: {session_id}")

print("\nData validation: PASS")
print(f"Distance samples: {len(distance_rows)}")
print(f"Camera samples: {len(camera_rows)}")
print(f"Diagnostic samples: {len(system_rows)}")
print(f"Total events: {len(event_ids)}")

print("\nTemporal alignment")
print(f"Aligned samples: {len(aligned_time)}")
print(f"Resampled points: {len(uniform_time)}")

print("\nZero-lag correlation")
print(f"Pearson r: {pearson:.6f}")
print(f"Spearman r: {spearman:.6f}")

print("\nHighest Pearson correlation")
print(f"Lag: {best_positive['lag_seconds']:.2f} s")
print(f"Pearson r: {best_positive['pearson_r']:.6f}")

print("\nStrongest absolute Pearson correlation")
print(f"Lag: {strongest_absolute['lag_seconds']:.2f} s")
print(
    f"Pearson r: "
    f"{strongest_absolute['pearson_r']:.6f}"
)

print("\nLag correlation results")

for row in lag_results:

    print(
        f"Lag: {row['lag_seconds']:+.2f} s | "
        f"Pearson: {row['pearson_r']:+.4f} | "
        f"Spearman: {row['spearman_r']:+.4f} | "
        f"N: {row['paired_samples']}"
    )

print(f"\nAnalysis directory: {output_dir}")