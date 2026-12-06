import csv
import time
import board
import adafruit_vl53l1x

from pathlib import Path
from noesis.core.event_bus import EventBus
from noesis.recording.csv_recorder import CSVRecorder
from noesis.processing.signal_processor import SignalProcessor


bus = EventBus()

i2c = board.I2C()
sensor = adafruit_vl53l1x.VL53L1X(i2c)

processor = SignalProcessor(
    window_size=5,
    obstacle_threshold=20,
    clear_threshold=22
)

recorder = CSVRecorder()

processed_dir = Path("data/processed")
processed_dir.mkdir(parents=True, exist_ok=True)

processed_path = processed_dir / (
    f"processed_{recorder.filepath.name}"
)

try:
    with processed_path.open(
        "x", newline="", encoding="utf-8"
    ) as processed_file:

        writer = csv.writer(processed_file)

        writer.writerow([
            "Session_ID",
            "Sample_ID",
            "Timestamp_Unix",
            "Sensor_ID",
            "Raw_cm",
            "Filtered_cm",
            "Baseline_State",
            "Average_State",
            "Hysteresis_State",
            "Window_Samples"
        ])

        def process_measurement(data):
            result = processor.process(data)

            writer.writerow([
                recorder.session_id,
                recorder.sample_id,
                result["timestamp"],
                result["source"],
                result["distance_cm"],
                round(result["filtered_cm"], 4),
                result["baseline_state"],
                result["average_state"],
                result["hysteresis_state"],
                result["window_samples"]
            ])

            processed_file.flush()

            print(
                f"[{result['source']}] "
                f"Raw: {result['distance_cm']:.2f} cm | "
                f"Filtered: {result['filtered_cm']:.2f} cm | "
                f"{result['hysteresis_state']}"
            )

        bus.subscribe(
            "distance_measured", recorder.record
        )

        bus.subscribe(
            "distance_measured", process_measurement
        )

        print("NOESIS - Integrated Signal Processing")

        sensor.start_ranging()

        try:
            while True:
                if sensor.data_ready:
                    distance = sensor.distance
                    sensor.clear_interrupt()

                    if distance is not None:
                        bus.publish(
                            "distance_measured",
                            {
                                "source": "distance_01",
                                "timestamp": time.time(),
                                "distance_cm": distance
                            }
                        )

                time.sleep(0.1)

        except KeyboardInterrupt:
            print("\nExperiment stopped")

        finally:
            sensor.stop_ranging()

finally:
    recorder.close()

print(f"Samples recorded: {recorder.sample_id}")
print(f"Raw data: {recorder.filepath}")
print(f"Processed data: {processed_path}")