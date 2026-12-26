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

- Verification of raw and processed dataset consistency.
- Improved timestamp formatting and elapsed time.
- Data replay.
- Sensor input validation.
- State representation and change detection.
## EXP-007 — Visual Sensor Verification

**Date:** 2026-12-26  
**Status:** PASS

**Objective**

Verify physical camera connectivity and establish programmatic access to image data.

**Configuration**

- Raspberry Pi 5
- Raspberry Pi Camera Module 3 NoIR Wide (IMX708)
- Picamera2
- Resolution: 640 × 480
- Pixel format: RGB888

**Results**

| Parameter | Result |
|---|---:|
| Frame shape | (480, 640, 3) |
| Data type | uint8 |
| Minimum pixel-channel value | 1 |
| Maximum pixel-channel value | 255 |
| Mean pixel-channel value | 107.05 |

**Conclusion**

The camera successfully delivers image data as NumPy arrays suitable for further computational processing.

**Technical note**

Picamera2 is provided through Raspberry Pi OS system packages. Access from the project virtual environment was enabled by setting `include-system-site-packages = true` in `pyvenv.cfg`.

---

## EXP-008 — Continuous Visual Acquisition

**Date:** 2026-12-26  
**Status:** PASS

**Objective**

Establish a baseline for continuous visual data acquisition before introducing image processing.

**Results**

| Parameter | Result |
|---|---:|
| Duration | 10.032 s |
| Captured frames | 303 |
| Acquisition rate | 30.20 FPS |
| Mean capture call duration | 33.11 ms |
| Minimum capture call duration | 1.01 ms |
| Maximum capture call duration | 34.75 ms |
| Standard deviation | 2.63 ms |

**Conclusion**

Continuous image acquisition at approximately 30 FPS was demonstrated under the tested configuration.

**Limitations**

Capture call duration does not represent complete sensor-to-application latency. Hardware-level frame loss and resource consumption were not measured.

---

## EXP-009 — Visual Change Detection

**Date:** 2026-12-26  
**Status:** PASS

**Objective**

Investigate whether differences between consecutive image frames provide a measurable representation of environmental change.

**Method**

- Convert consecutive frames to signed integer arrays.
- Calculate absolute pixel-channel differences.
- Calculate mean and maximum differences.
- Compare stationary and dynamic environmental conditions.

**Results**

| Parameter | Trial 01 | Trial 02 |
|---|---:|---:|
| Frame comparisons | 98 | 98 |
| Minimum mean change | 0.60 | 0.67 |
| Maximum mean change | 1.17 | 71.04 |
| Maximum channel difference | 51 | 213 |

Trial 01 contained no intentional environmental movement. Trial 02 included periods of hand movement and stationary conditions.

**Conclusion**

Frame differencing provides a measurable distinction between relatively stationary and changing visual conditions.

**Limitations**

- Visual change does not necessarily represent physical movement.
- Lighting, automatic exposure and focus may influence measurements.
- Global mean change may obscure small local changes.
- Movement transitions were not independently timestamped.
- No universal detection threshold has been established.

---

## EXP-010 — Visual Sensor Integration

**Date:** 2026-12-26  
**Status:** PASS

**Objective**

Integrate visual processing into the existing event-driven architecture.

**Implementation**

A hardware-independent `VisualProcessor` module was introduced.

Event flow:

`Camera → visual_frame_captured → EventBus → VisualProcessor → visual_frame_processed → EventBus → Logger`

The processor maintains independent previous-frame histories for individual camera sources.

**Results**

- Successful publication and processing of visual events.
- Correct handling of the initial frame.
- Typical stationary mean change: approximately 0.63–0.66.
- Maximum observed mean change: 96.29.
- Maximum observed channel difference: 248.
- Six new unit tests passed.
- Total unit tests: 25/25.

**Conclusion**

Visual processing operates independently of physical camera acquisition and integrates successfully with the existing EventBus.

**Limitations**

Multiple-camera isolation was verified using synthetic data only. Physical multi-camera acquisition and frame-shape changes have not been tested.

---

## EXP-011 — Multimodal Sensor Acquisition

**Date:** 2026-12-26  
**Status:** PASS

**Objective**

Evaluate simultaneous distance and visual acquisition using the existing synchronous event-driven architecture.

**Configuration**

- Distance sensor: VL53L1X
- Visual sensor: Camera Module 3 NoIR Wide
- Distance acquisition target: 10 Hz
- Visual acquisition target: 5 FPS
- Experiment duration: 30 seconds
- Single sequential acquisition loop
- Independent sensory processing modules

**Results**

| Parameter | Trial 01 | Trial 02 |
|---|---:|---:|
| Duration | 30.000 s | 30.000 s |
| Distance samples | 299 | 299 |
| Visual frames | 150 | 150 |
| Distance acquisition rate | 9.97 Hz | 9.97 Hz |
| Visual acquisition rate | 5.00 FPS | 5.00 FPS |

**Observations**

Trial 01 produced repeated zero-distance readings. The distance sensor was positioned too close to the Raspberry Pi board.

After repositioning the sensor, Trial 02 produced more plausible distance measurements and transitions between CLEAR and OBSTACLE states.

The two sensory streams demonstrated different responses to environmental changes, indicating that they provide distinct rather than interchangeable information.

**Conclusion**

The synchronous architecture supports both sensory streams at the tested acquisition rates without requiring additional threads.

**Limitations**

- Sensor measurement validity is not yet explicitly assessed.
- Distance measurement accuracy was not independently verified.
- Hardware-level synchronisation was not established.
- CPU and memory consumption were not measured.
- No sensor fusion was performed.
- Performance limits remain unknown.

---

## EXP-012 — Multimodal Data Recording

**Date:** 2026-12-26  
**Status:** PASS — integration and partial file validation

**Objective**

Introduce a reusable recording mechanism for multiple sensory streams while maintaining acquisition performance and a shared session timeline.

**Implementation**

A new `MultimodalRecorder` module was introduced without modifying the existing `CSVRecorder`.

The recording architecture supports:

- Shared session identifiers.
- Independent sample numbering for each sensor.
- Global recorded-event numbering.
- UTC timestamps.
- Shared monotonic elapsed time.
- Configurable stream-specific fields.
- Separate CSV files within individual session directories.

**Results**

| Parameter | EXP-011 | EXP-012 |
|---|---:|---:|
| Duration | 30.000 s | 30.000 s |
| Distance samples | 299 | 299 |
| Visual frames | 150 | 150 |
| Distance acquisition rate | 9.97 Hz | 9.97 Hz |
| Visual acquisition rate | 5.00 FPS | 5.00 FPS |
| Recorded events | N/A | 449 |

**Session ID**

`13aaea346e39488f8106fb6f624624c5`

**Sensory observations**

| Parameter | Result |
|---|---:|
| Typical stationary distance | Approximately 36.7 cm |
| Minimum reported distance | 1.60 cm |
| Maximum visual mean change | 34.03 |
| Maximum visual channel difference | 233 |
| CLEAR to OBSTACLE transitions | 2 |
| OBSTACLE to CLEAR transitions | 2 |

**Validation**

- Both sensory streams were successfully recorded.
- CSV structure was inspected.
- Independent sample numbering was observed.
- Global event numbering was observed.
- Initial visual change values were correctly left empty.
- Twelve new unit tests passed.
- Total unit tests: 37/37.
- Unit test execution time: 0.039 seconds.

**Conclusion**

Multimodal recording was successfully integrated without an observable reduction in aggregate acquisition rates during the tested 30-second session.

**Limitations**

- Complete cross-file event integrity has not yet been independently verified.
- Raw visual frames are not retained.
- Elapsed time represents recording time rather than physical measurement time.
- Event IDs represent recording order rather than physical acquisition order.
- Very short distance readings remain unvalidated.
- Disk failure handling and long-duration recording have not been evaluated.
- Resource consumption and sampling jitter remain unmeasured.

---

## Development Milestone — Multimodal Sensory Infrastructure

**Date:** 2026-12-26

| Module | Unit tests passed |
|---|---:|
| EventBus | 5/5 |
| CSVRecorder | 6/6 |
| SignalProcessor | 8/8 |
| VisualProcessor | 6/6 |
| MultimodalRecorder | 12/12 |
| **Total** | **37/37** |

NOESIS currently supports two physical sensory modalities, independent signal processing, synchronous event distribution and structured multimodal data recording.

The current implementation represents sensory infrastructure, not an integrated perceptual or cognitive architecture.

**Next research stage: EXP-013 — Resource Utilisation and Sampling Stability**

- Establish CPU utilisation baseline.
- Measure process and system memory consumption.
- Evaluate sampling interval distributions and jitter.
- Assess performance headroom before introducing additional sensors.

## EXP-013 — Resource Utilisation and Sampling Stability

Date: 2026-12-26
Status: PASS

### Objective

Evaluate resource utilisation and temporal stability during
continuous multimodal acquisition, processing, recording
and system diagnostics.

### Implementation

- Introduced the ResourceMonitor module.
- Added CPU utilisation, memory utilisation and CPU
  temperature measurements.
- Integrated system diagnostics as an independent event
  stream within the existing EventBus architecture.
- Introduced monotonic acquisition timestamps and
  per-stream sampling intervals.
- Extended multimodal recording to three data streams.
- Added 10 automated tests for ResourceMonitor.

### Experimental configuration

- Hardware: Raspberry Pi 5, 8 GB RAM
- Distance sensor: VL53L1X
- Camera: Raspberry Pi Camera Module 3 NoIR Wide
- Image resolution: 640 x 480
- Experiment duration: 120 seconds
- Target distance sampling rate: 10 Hz
- Target visual sampling rate: 5 FPS
- Target diagnostic sampling rate: 1 Hz

### Experimental protocol

Three planned environmental phases:

- 0–40 s: static environment
- 40–80 s: dynamic environment
- 80–120 s: static environment

Trial 01 was disturbed and excluded from the reference
analysis. Trial 02 was selected as the reference session.

Session ID:
54ce9744a4214ba591382e39d23daae8

### Results

Actual duration: 120.001 s

| Stream | Samples | Actual rate |
|---|---:|---:|
| Distance | 1195 | 9.9583 Hz |
| Camera | 598 | 4.9833 FPS |
| Diagnostics | 119 | 0.9917 Hz |
| Total | 1912 | — |

### Resource utilisation

- Typical normalised NOESIS CPU utilisation: 2–2.25%
- Maximum observed system CPU utilisation: 10.6%
- Maximum observed process RSS: 75.36 MiB
- CPU temperature range: 43.55–46.85°C

No indications of CPU saturation or thermal instability
were observed during the reference session.

### Sampling stability

All intervals are expressed in milliseconds.

| Metric | Distance | Camera | Diagnostics |
|---|---:|---:|---:|
| Target | 100 | 200 | 1000 |
| Mean | 100.4444 | 200.8887 | 1002.8551 |
| Minimum | 99.8070 | 199.7794 | 1000.0093 |
| Maximum | 103.0762 | 203.5853 | 1006.4828 |
| Jitter (SD) | 0.3587 | 0.4199 | 1.8914 |
| Mean error | 0.4444 | 0.8887 | 2.8551 |
| CV (%) | 0.357 | 0.209 | 0.189 |

All three streams demonstrated a coefficient of variation
below 0.4%.

### Automated validation

47 automated tests passed in 0.052 seconds.

No regressions were detected by the existing test suite.

### Limitations

- Acquisition timestamps represent software-level data
  retrieval rather than physical sensor measurement times.
- Environmental phase transitions were not independently
  timestamped.
- Diagnostic monitoring introduces additional overhead.
- Sensor console logging was reduced compared with EXP-012,
  limiting direct performance comparisons.
- The scheduling mechanism permits cumulative timing drift.
- The experiment does not establish maximum system capacity
  or long-term memory stability.
- Independent validation of diagnostic measurements
  remains outstanding.

### Conclusion

The current synchronous architecture supports continuous
multimodal acquisition, processing, recording and resource
monitoring with low observed resource utilisation and
consistent software-level sampling intervals.

There is currently no demonstrated performance requirement
to introduce concurrency or replace the synchronous
EventBus architecture.

The reference session establishes a performance baseline
for subsequent architectural extensions.

### Next experiment

EXP-014 — Temporal Cross-modal Correlation

Investigate temporal relationships between independently
acquired sensory streams before introducing explicit
sensor fusion or higher-level event interpretation.

### Physical sensor configuration

Both sensors were oriented in the same general direction
but positioned on opposite sides of the Raspberry Pi board.

The camera was positioned slightly forward relative to
the distance sensor, introducing both lateral and
longitudinal spatial offsets.

The sensors had partially overlapping fields of view.
Their relative positions and orientations were not
precisely measured or calibrated.

Consequently, observed temporal offsets may reflect
sensor geometry, object trajectories and differences
in spatial coverage rather than processing latency.

### Spatial Context and Sensor Complementarity

Sensor integration must not assume that all sensory
modalities observe the same region of the environment.

Sensors may provide redundant, complementary or
conflicting information.

The absence of cross-modal correlation must not be
interpreted as evidence of sensor failure or invalid
observations.

Future integration mechanisms must account for sensor
position, orientation, spatial coverage and temporal
alignment before evaluating cross-modal consistency.

## EXP-014 — Temporal Cross-modal Correlation

Date: 2026-12-26
Status: COMPLETED
Type: Offline exploratory data analysis

### Objective

Investigate temporal relationships between distance
measurements and visual changes without assuming that
both sensors observe the same physical events.

### Data source

EXP-013 — Trial 02

Session ID:
54ce9744a4214ba591382e39d23daae8

- Distance samples: 1195
- Camera samples: 598
- Diagnostic samples: 119
- Total recorded events: 1912
- Aligned samples: 596
- Resampled points: 598

### Methodology

Distance activity was calculated as the total absolute
distance change within each camera frame interval,
divided by the interval duration.

Linear interpolation was used to align distance
measurements with camera frame boundaries.

Both signals were subsequently resampled onto a
uniform 200 ms time grid.

Pearson and Spearman correlations were calculated
at zero lag and across temporal offsets ranging
from -2.0 to +2.0 seconds.

### Global correlation results

| Dataset | Pearson | Spearman |
|---|---:|---:|
| Aligned | 0.1366 | 0.5039 |
| Resampled | 0.1898 | 0.5624 |

Maximum Pearson correlation:
0.3893 at +0.6 seconds.

Maximum Spearman correlation:
0.5985 at +1.6 seconds.

Positive lag indicates that distance activity
precedes visual activity in the correlation analysis.

These offsets do not establish physical sensor
or processing latency.

### Phase-specific analysis

Nominal experimental phases:

- Static I: 0–40 seconds
- Dynamic: 40–80 seconds
- Static II: 80–120 seconds

Aligned data:

| Phase | Samples | Pearson | Spearman |
|---|---:|---:|---:|
| Static I | 199 | 0.0694 | 0.0104 |
| Dynamic | 199 | -0.2125 | -0.3051 |
| Static II | 198 | 0.1238 | 0.0339 |

The positive global correlation was not maintained
within individual experimental phases.

### Sensitivity analysis

Transition margins of 1, 3 and 5 seconds were
excluded around the nominal phase boundaries.

Spearman correlation — aligned data:

| Margin | Static I | Dynamic | Static II |
|---|---:|---:|---:|
| 0 s | 0.0104 | -0.3051 | 0.0339 |
| 1 s | 0.0098 | -0.3315 | 0.0108 |
| 3 s | 0.0013 | -0.3297 | 0.0404 |
| 5 s | 0.0074 | -0.2848 | 0.0288 |

Spearman correlation — resampled data:

| Margin | Static I | Dynamic | Static II |
|---|---:|---:|---:|
| 0 s | -0.0097 | -0.2422 | 0.0144 |
| 1 s | -0.0012 | -0.2998 | -0.0170 |
| 3 s | -0.0214 | -0.3039 | -0.0022 |
| 5 s | -0.0006 | -0.2393 | -0.0163 |

The qualitative correlation pattern remained
consistent across all tested margins and both
data representations.

### Findings

- Global correlation may primarily reflect shared
  periods of environmental activity.
- Global correlation does not establish correspondence
  between individual sensory observations.
- Interpolation affects correlation magnitude.
- Temporal correlation alone is insufficient for
  identifying common physical events.
- Sensor complementarity must be distinguished
  from sensor disagreement.

### Architectural implications

Future NOESIS configurations will include additional
distance sensors observing different spatial regions.

Cross-modal correlation must not be treated as
a requirement for valid sensory integration.

Future integration mechanisms should account for:

- Sensor position and orientation
- Spatial coverage
- Temporal alignment
- Independent sensory observations
- Complementary and redundant information

### Limitations

- Single experimental session.
- Uncalibrated sensor geometry.
- Partially overlapping fields of view.
- Manually timed experimental phases.
- No independently recorded movement markers.
- No independent physical ground truth.
- Potential influence of measurement noise and outliers.
- Temporal dependence between consecutive samples.
- Exploratory lag selection without independent validation.

### Conclusion

The temporal analysis pipeline was successfully
executed and its results were evaluated using
phase-specific and sensitivity analyses.

The findings support further investigation of
multimodal activity detection but do not establish
event-level sensor correspondence.

No sensor fusion algorithm was implemented.

### Next experiment

EXP-015 — Experimental Event Markers

Introduce timestamped experimental annotations
within the existing recording infrastructure.

Experimental annotations must remain separate
from autonomous sensory interpretation.

## EXP-015 — Experimental Event Markers

Date: 2026-12-26
Status: COMPLETED
Type: Infrastructure development and integration testing

### Objective

Introduce timestamped experimental annotations during
continuous multimodal acquisition without interrupting
sensor processing or compromising sampling stability.

### Implementation

A new independent module was introduced:

- noesis/experimental/event_markers.py
- tests/test_event_markers.py
- experiments/exp_015_event_markers.py

The EventMarkers module provides non-blocking keyboard
input through an interactive Linux terminal.

Experimental annotations are published through the
existing EventBus and recorded by MultimodalRecorder
in a separate stream: experiment_markers.csv.

All streams share the same Session_ID, global Event_ID
sequence and acquisition time reference.

### Supported markers

Keyboard-generated:

- MOVEMENT_START (S)
- MOVEMENT_END (E)
- MANUAL_MARKER (M)
- EXPERIMENT_STOP (Q)

Automatically generated:

- EXPERIMENT_START
- EXPERIMENT_END
- EXPERIMENT_INTERRUPTED

The origin field distinguishes automatic markers
from keyboard-generated annotations.

### Unit testing

13 new unit tests were introduced.

Total project tests: 60
Passed: 60
Failed: 0

The tests cover marker creation, keyboard mapping,
timestamps, non-blocking input and terminal restoration.

### Experimental configuration

The acquisition configuration from EXP-013 was retained:

- Distance sensor: 10 Hz
- Camera: 5 Hz
- Resource monitoring: 1 Hz
- Camera resolution: 640 x 480
- Maximum duration: 120 seconds

Experimental markers are event-driven and have no
fixed sampling frequency.

### Integration trials

| Parameter | Trial 01 | Trial 02 | Trial 03 |
|---|---:|---:|---:|
| Duration (s) | 120.000 | 44.146 | 4.122 |
| Distance samples | 1194 | 440 | 42 |
| Camera frames | 597 | 220 | 21 |
| Diagnostic samples | 119 | 44 | 4 |
| Experimental markers | 8 | 5 | 3 |
| Total events | 1918 | 709 | 70 |
| Termination | Automatic | Q | Ctrl+C |

### Session directories

Trial 01:
session_20261226_163535_535b2970

Trial 02:
session_20261226_164240_90e213ae

Trial 03:
session_20261226_164459_76f504b9

### Sampling stability

Mean sampling interval (ms):

| Stream | EXP-013 | Trial 01 | Trial 02 | Trial 03 |
|---|---:|---:|---:|---:|
| Distance | 100.4444 | 100.5151 | 100.5190 | 100.3900 |
| Camera | 200.8887 | 201.0306 | 201.0362 | 200.7682 |
| System | 1002.8551 | 1003.5743 | 1000.8204 | 1000.2951 |

Sampling jitter, population standard deviation (ms):

| Stream | EXP-013 | Trial 01 | Trial 02 | Trial 03 |
|---|---:|---:|---:|---:|
| Distance | 0.3587 | 0.3395 | 0.3262 | 0.2754 |
| Camera | 0.4199 | 0.5128 | 0.4894 | 0.3942 |
| System | 1.8914 | 2.4045 | 1.1704 | 0.1558 |

No practically significant deterioration in sampling
stability was observed under the tested conditions.

The trials differ in duration and are not sufficient
to establish statistically equivalent performance.

### Annotation consistency

Trial 01 contained two complete movement cycles and
one unmatched MOVEMENT_END marker.

A MANUAL_MARKER was recorded before the unmatched
MOVEMENT_END.

The original annotation sequence was preserved.

Trial 02 contained a correctly paired movement cycle
and successful controlled termination through Q.

Trial 03 demonstrated successful interruption
handling through Ctrl+C, including the generation
of EXPERIMENT_INTERRUPTED and EXPERIMENT_END.

### Architectural implications

Experimental annotations must remain separate from
autonomous sensory interpretation.

Human-generated markers describe the experimental
protocol and must not be treated as information
independently acquired by NOESIS.

This separation reduces the risk of data leakage
in future perception and learning experiments.

Original experimental annotations must be preserved,
including incomplete or inconsistent sequences.

Validation and interpretation should be performed
in a separate analytical layer.

### Limitations

- Marker timestamps represent keyboard processing
  time rather than exact physical event onset.
- Human reaction time and SSH latency remain unknown.
- Keyboard polling shares the acquisition loop.
- Rapid consecutive keyboard inputs have not been
  systematically tested.
- Annotation sequence validation is not implemented.
- Trial durations differ.
- Trial 03 is insufficient for performance evaluation.
- Full CSV integrity for Trials 02 and 03 remains
  independently unverified.
- Terminal restoration after physical interruption
  has not been independently confirmed.

### Conclusion

Experimental event markers were successfully
integrated into the multimodal acquisition pipeline.

All three termination mechanisms were demonstrated
without reported runtime errors.

The infrastructure now supports timestamped human
annotations alongside independent sensory observations.

### Next experiment

EXP-016 — Experimental Phase Validation

Develop an independent analytical module for
validating annotation sequences, identifying
experimental phases and reporting ambiguities
without modifying original recorded data.

## EXP-016 — Experimental Phase Validation

**Date:** 2026-12-26
**Status:** COMPLETED
**Type:** Offline experimental validation

### Objective

Develop a deterministic mechanism for reconstructing
experimental phases from recorded event markers,
identifying annotation inconsistencies and explicitly
representing uncertainty.

### Implementation

Introduced:

- noesis/experimental/phase_validator.py
- tests/test_phase_validator.py
- experiments/exp_016_phase_validation.py

The ExperimentalPhaseValidator implements a
finite-state approach to annotation interpretation.

Supported phase classifications:

- STATIC
- DYNAMIC
- UNCERTAIN

The validator distinguishes annotation validity
from experiment termination status.

Manual markers remain semantically neutral.

Original recorded data are preserved.

### Unit Testing

20 new unit tests were introduced.

Total project tests: 80
Passed: 80
Failed: 0
Execution time: 0.057 seconds

### Experimental Configuration

Offline analysis of three previously recorded
sessions from EXP-015.

No additional sensory acquisition was required.

### Results

| Metric | Trial 01 | Trial 02 | Trial 03 |
|---|---|---|---|
| Duration (s) | 120.000 | 44.146 | 4.122 |
| Markers | 8 | 5 | 3 |
| Phases | 6 | 3 | 1 |
| Static (s) | 49.562 | 24.268 | 4.122 |
| Dynamic (s) | 39.307 | 19.878 | 0 |
| Uncertain (s) | 31.131 | 0 | 0 |
| Warnings | 1 | 0 | 0 |
| Status | VALID_WITH_WARNINGS | VALID | VALID |
| Termination | AUTOMATIC | CONTROLLED_STOP | INTERRUPTED |

All three sessions produced the expected
validation outcomes.

### Annotation Inconsistency

Trial 01 contained an unmatched MOVEMENT_END
marker at 111.922623 seconds.

The validator classified the interval between
approximately 80.792 and 111.923 seconds as
UNCERTAIN.

This represented 25.94% of the experimental
duration.

The preceding MANUAL_MARKER was not interpreted
as a substitute for MOVEMENT_START.

The remaining phases retained their classifications.

### Generated Outputs

Each session contains an exp_016_analysis directory
with:

- experimental_phases.csv
- validation_report.json

### Architectural Implications

Experimental annotation validation remains
independent of autonomous sensory processing.

Annotation inconsistencies are represented explicitly
rather than silently corrected using sensory data.

This separation reduces the risk of circular
validation in subsequent perception experiments.

### Limitations

- Phase classifications represent human annotations,
  not independently verified environmental states.
- The initial STATIC state is a protocol assumption.
- Annotation timestamps may include human reaction
  time and input-processing delays.
- Complete sensory CSV integrity was not evaluated
  by this experiment.
- Unit tests do not exhaust all possible malformed
  annotation sequences.
- Only three recorded sessions were evaluated.

### Conclusion

The experiment demonstrated deterministic phase
reconstruction, detection of annotation
inconsistencies and explicit uncertainty handling
across three experiment termination scenarios.

### Next Experiment

EXP-017 — Phase-Based Multimodal Analysis

Associate recorded sensory observations and
resource measurements with validated experimental
phases and evaluate phase-specific behaviour.

## EXP-017 — Session Integrity Validation

**Date:** 2026-12-26
**Status:** COMPLETED
**Type:** Offline validation / Data integrity

### Objective

Develop and evaluate a reusable session integrity validation
mechanism capable of detecting structural, temporal and
identification inconsistencies across multimodal recordings.

The validator operates independently of experimental phase
validation and sensor-specific interpretation.

### Implementation

New components:

- noesis/validation/session_integrity.py
- tests/test_session_integrity.py
- experiments/exp_017_session_integrity.py

The SessionIntegrityValidator uses configurable stream schemas,
allowing additional sensor streams to be introduced without
modifying the core validation logic.

Validation includes:

- Required stream availability.
- Required column availability.
- Duplicate column detection.
- CSV row structure.
- Shared session identity.
- Sensor identity consistency.
- Sequential local Sample_ID values.
- Unique and continuous global Event_ID values.
- Valid UTC timestamps.
- Valid elapsed and acquisition times.
- Local and global acquisition chronology.
- Sampling interval consistency.
- Total record count reconciliation against experiment logs.

The sampling interval comparison uses a tolerance of 0.002 ms
to accommodate numerical rounding in recorded timestamps.

The validator operates in read-only mode and does not modify
the original recordings.

### Validation Statuses

- VALID: No detected errors or warnings.
- VALID_WITH_WARNINGS: Non-critical issues detected.
- INVALID: One or more integrity violations detected.

Empty streams are classified as warnings because a session
may terminate before every registered sensor produces data.

### Unit Testing

29 new unit tests were introduced.

Total project tests: 109
Passed: 109
Failed: 0
Execution time: 0.085 seconds

Synthetic test sessions were deliberately modified to evaluate
the detection of structural and temporal inconsistencies.

Original file preservation was also verified through
byte-level comparison before and after validation.

### Experimental Results

Four previously recorded sessions were evaluated.

| Session | Expected records | Observed records | Unique Event IDs | Status |
|---|---:|---:|---:|---|
| EXP-013 Trial 02 | 1912 | 1912 | 1912 | VALID |
| EXP-015 Trial 01 | 1918 | 1918 | 1918 | VALID |
| EXP-015 Trial 02 | 709 | 709 | 709 | VALID |
| EXP-015 Trial 03 | 70 | 70 | 70 | VALID |
| Total | 4609 | 4609 | 4609 | |

### Stream Distribution

| Stream | Records |
|---|---:|
| Distance | 2871 |
| Camera | 1436 |
| System diagnostics | 286 |
| Experimental markers | 16 |
| Total | 4609 |

### Overall Results

- Sessions validated: 4
- Valid sessions: 4
- Sessions with warnings: 0
- Invalid sessions: 0
- Records examined: 4609
- Detected errors: 0
- Detected warnings: 0

All four sessions satisfied the implemented structural and
temporal integrity requirements.

Recorded totals matched the corresponding experiment logs.

### Session References

EXP-013 Trial 02:
session_20261226_153514_54ce9744

EXP-015 Trial 01:
session_20261226_163535_535b2970

EXP-015 Trial 02:
session_20261226_164240_90e213ae

EXP-015 Trial 03:
session_20261226_164459_76f504b9

Each session contains an independent validation report:

exp_017_analysis/integrity_report.json

### Architectural Implications

Session integrity and experimental annotation validity
represent separate dimensions of data quality.

EXP-015 Trial 01 demonstrated this distinction:

- Session integrity: VALID
- Experimental phase validation: VALID_WITH_WARNINGS

A structurally consistent recording may contain uncertain
or inconsistent human annotations.

The architecture must therefore preserve the distinction
between recording integrity, experimental interpretation
and physical sensor validity.

Session integrity validation should precede downstream
quantitative analysis.

### Limitations

Successful validation does not establish:

- Physical accuracy of sensor measurements.
- Absence of measurements lost before recording.
- Authenticity of recorded measurement values.
- Semantic validity of experimental annotations.
- Correctness of previously derived analytical results.

Measurement-specific fields are currently checked for
column availability, rather than comprehensive value validity.

Global acquisition chronology is evaluated under the
current synchronous recording architecture. This requirement
may need revision when asynchronous acquisition is introduced.

Expected record counts are obtained from experiment logs
rather than independently generated acquisition counters.

### Research Record Clarification

EXP-017 provides reproducible structural validation of the
four evaluated sessions.

Earlier detailed phase-level statistics and sensitivity
analysis estimates associated with EXP-013 and EXP-014
must remain unverified until reproduced directly from
the recorded datasets using documented analytical procedures.

Structural validation alone does not confirm those results.

### Conclusion

EXP-017 successfully established a reusable session integrity
validation layer for the current NOESIS recording architecture.

The evaluated sessions satisfy the implemented integrity
requirements and are suitable for further analysis within
the documented methodological limitations.

### Next Experiment

EXP-018 — Phase-Based Multimodal Analysis

Integrate validated session recordings with experimental
phase boundaries to evaluate sensory behaviour across
STATIC, DYNAMIC and UNCERTAIN intervals.

## EXP-018 — Phase-Based Multimodal Analysis

**Date:** 2026-12-26
**Status:** COMPLETED
**Type:** Offline multimodal data analysis

### Objective

Develop a reusable analytical component for assigning
recorded multimodal observations to validated experimental
phases and generating descriptive statistics.

### Implementation

New components:

- noesis/analysis/__init__.py
- noesis/analysis/phase_analyzer.py
- tests/test_phase_analyzer.py
- experiments/exp_018_phase_analysis.py

The PhaseAnalyzer supports:

- Temporal assignment of observations.
- Independent analysis of experimental phases.
- Explicit preservation of uncertain intervals.
- Identification of unassigned observations.
- Descriptive statistical analysis.
- Missing and invalid value identification.
- Preservation of original recorded data.

### Unit Testing

33 new unit tests were introduced.

Total project tests: 142
Passed: 142
Failed: 0
Execution time: 0.088 seconds

### Experimental Protocol Clarification

The three EXP-015 trials were conducted to evaluate
experimental event marker functionality.

Movement markers represented simulated experimental
phase transitions rather than deliberately introduced
physical movement or obstacles.

According to the experimenter, the environment remained
substantially unchanged throughout these trials.

Consequently, STATIC and DYNAMIC classifications
represent annotated protocol states rather than
independently verified physical environmental states.

### Experimental Results

| Metric | Trial 01 | Trial 02 | Trial 03 |
|---|---:|---:|---:|
| Experimental phases | 6 | 3 | 1 |
| Records analysed | 1910 | 704 | 67 |
| Assigned records | 1910 | 704 | 67 |
| Unassigned records | 0 | 0 | 0 |
| Session integrity | VALID | VALID | VALID |
| Phase validation | VALID_WITH_WARNINGS | VALID | VALID |

Total records analysed: 2681
Successfully assigned: 2681
Assignment rate: 100%

### Phase Distribution

| Stream | STATIC | DYNAMIC | UNCERTAIN | Total |
|---|---:|---:|---:|---:|
| Distance | 777 | 589 | 310 | 1676 |
| Camera | 389 | 294 | 155 | 838 |
| System diagnostics | 76 | 60 | 31 | 167 |
| Total | 1242 | 943 | 496 | 2681 |

All uncertain observations were preserved.

### Descriptive Statistics — Trial 02

| Metric | STATIC 1 | DYNAMIC | STATIC 2 |
|---|---:|---:|---:|
| Mean distance (cm) | 45.239 | 45.217 | 45.278 |
| Raw distance SD (cm) | 0.232 | 0.239 | 0.212 |
| Filtered distance SD (cm) | 0.108 | 0.104 | 0.082 |
| Visual mean change | 0.6354 | 0.6334 | 0.6233 |
| Visual change SD | 0.0358 | 0.0581 | 0.0269 |
| Normalised process CPU (%) | 2.163 | 2.250 | 2.250 |
| Process RAM (MiB) | 73.50 | 74.26 | 74.57 |

Distance filtering reduced the observed standard
deviation by approximately 53.6% to 61.1%.

No substantial change in mean measured distance
or mean visual activity was observed between
annotated phases.

These results are consistent with the absence of
deliberately introduced environmental changes.

Trial 02 produced 42 descriptive metric summaries,
with no invalid values and five expected missing
metric values associated with sensor initialisation.

### Generated Outputs

Each session contains an exp_018_analysis directory:

- distance_01_annotated.csv
- camera_01_annotated.csv
- system_01_annotated.csv
- phase_summary.csv
- phase_metrics.csv
- analysis_report.json

### Architectural Implications

Three distinct information layers must be maintained:

1. Experimental protocol state.
2. Physical environmental state.
3. Sensor-derived observed state.

Experimental annotations must not be interpreted
as independent evidence of physical movement.

Individual sensory modalities must remain independently
interpretable, particularly when sensors observe
different spatial regions.

### Limitations

- No controlled physical stimuli were introduced.
- Experimental markers do not establish physical
  ground truth.
- Sensor-derived features may include observations
  from preceding experimental phases.
- Phase durations and sample counts differ.
- Detailed descriptive results were reviewed for
  Trial 02 only.
- The experiment does not establish movement
  detection accuracy.

### Conclusion

EXP-018 successfully established a reusable framework
for phase-based multimodal analysis, descriptive
statistics and explicit uncertainty preservation.

The recorded sessions provide an initial reference
for sensory variability under substantially unchanged
environmental conditions.

### Next Experiment

EXP-019 — Controlled Sensory Response

Investigate independent sensory responses to controlled
physical stimuli and compare them with reference
observations obtained under static conditions.