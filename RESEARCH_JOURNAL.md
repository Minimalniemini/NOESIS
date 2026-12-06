# NOESIS — Research Journal

## 2026-12-06 — Initial sensory experiments

### Objective

Investigate the acquisition, transmission and
interpretation of physical sensory data.

### Hardware

- Raspberry Pi 5 (8 GB)
- Adafruit VL53L1X distance sensor
- I2C communication (address 0x29)

### Experiments

- EXP-001: Simulated distance measurements
- EXP-002: Physical distance measurements
- EXP-003: Physical sensor and Event Bus integration

### Results

Successful acquisition and distribution of physical
distance measurements through the Event Bus.

A threshold of 20 cm was used for basic obstacle
classification.

Three recorded measurement series were analysed:

| Metric | Series 1 | Series 2 | Series 3 |
|---|---:|---:|---:|
| Samples | 42 | 89 | 323 |
| Mean (cm) | 25.02 | 19.54 | 19.49 |
| Min (cm) | 24.8 | 19.0 | 19.0 |
| Max (cm) | 25.8 | 20.1 | 20.2 |
| Sample SD (cm) | 0.175 | 0.195 | 0.203 |
| Classification changes | 0 | 5 | 17 |

### Observations

Measurement variability can cause unstable
classification near a fixed decision threshold,
even under stationary conditions.

### Limitations

- No verified ground-truth distance.
- No recorded timestamps in the collected log.
- Limited measurement conditions.
- Only one physical sensor tested.

### Hypothesis

Temporal filtering and state-dependent classification
may improve perceptual stability without excessively
delaying responses to environmental changes.

### Next experiment

EXP-004: Comparison of raw threshold classification,
moving average filtering and hysteresis.

## EXP-004 — Signal Filtering and State Stability

Date: 2026-12-06

### Research Question

How do temporal filtering and state-dependent
classification affect perceptual stability and
responsiveness to environmental changes?

### Methods

Three mechanisms were compared using identical
physical distance measurements:

1. Baseline threshold classification (20 cm).
2. Moving average (5 samples).
3. Hysteresis (20 cm / 22 cm).

### Static Experiments

Four stationary measurement series were collected,
providing a total of 292 samples.

| Trial | Samples | Mean distance (cm) |
|---|---:|---:|
| S1 | 55 | 18.58 |
| S2 | 59 | 14.39 |
| S3 | 83 | 28.30 |
| S4 | 95 | 20.11 |

### Threshold Stability

Trial S4 investigated classification stability
near the 20 cm threshold.

| Method | State transitions |
|---|---:|
| Baseline | 22 |
| Moving Average | 4 |
| Hysteresis | 0 |

The initial UNKNOWN-to-OBSTACLE transition
was excluded from the hysteresis count.

### Dynamic Experiment

During rapid environmental changes, the moving
average delayed obstacle classification by up
to three additional samples in the observed
example.

Hysteresis responded immediately to the first
measurement below the lower threshold.

### Findings

- Temporal filtering reduces signal variability.
- Filtering can delay responses to rapid changes.
- Hysteresis improves classification stability.
- State-dependent classification introduces
  dependence on previous sensory information.
- Stability does not necessarily imply accuracy.

### Limitations

- Sensor not permanently mounted.
- No verified ground-truth distances.
- No recorded measurement timestamps.
- Experimental thresholds and window size.
- Limited environmental conditions.

### Next Steps

- Automated CSV data recording.
- Reproducible data replay.
- Modular signal processing.
- State representation and change detection.

## 2026-12-06 — Recording and Processing Infrastructure

### Implemented Components

- CSVRecorder
- SignalProcessor with independent sensor histories
- Configurable moving average and hysteresis
- Automated raw and processed data recording

### Validation

19 unit tests executed with no reported failures:

- EventBus: 5 tests
- CSVRecorder: 6 tests
- SignalProcessor: 8 tests

### Physical Experiments

EXP-005 — Data Recording
- 101 samples recorded.
- Unique session identifier.
- Automated CSV generation.
- UTC timestamps.

EXP-006 — Integrated Signal Processing
- 89 samples recorded.
- Raw and processed datasets generated.
- Shared session and sample identifiers.
- Successful integration of existing components.

### Architectural Decisions

- Each sensor maintains an independent measurement
  history and classification state.
- Spatial information must be preserved.
- Raw sensory data remain separate from processed data.
- Research data storage is independent of future
  cognitive memory mechanisms.

### Pending Work

- Independent statistical analysis in Excel.
- Verification of raw and processed dataset consistency.
- Improved timestamp formatting and elapsed time.
- Data replay.
- Sensor input validation.
- State representation and change detection.