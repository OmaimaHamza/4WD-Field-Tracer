# 4WD Field Tracer

**A low-cost embedded robotic system for automated sports-field marking**

4WD Field Tracer is a four-wheel-drive mobile robot developed to reproduce sports-field markings at reduced scale. The system combines an Arduino-based controller, a gyroscope-assisted turning mechanism, time-calibrated linear motion and a physical pen attached to the chassis.


<p align="center">
  <img src="images/readme/prototype.jpg" alt="Photograph of the physical 4WD Field Tracer prototype with the electronic components and marking pen" width="680">
</p>

*Figure 1. The physical 4WD Field Tracer prototype developed during the project.*

[System design](#system-design) · [Motion control](#motion-control) · [Experimental evaluation](#experimental-evaluation) · [Getting started](#getting-started) · [Research and future work](#research-and-future-work)

## Overview

Manual field marking requires carefully measured distances, consistent line alignment and considerable intervention. This project explores whether a low-cost mobile robot can automate basic geometric marking using accessible hardware rather than an expensive positioning system.

The implementation progressed through two stages:

| Stage | Implementation | Purpose |
| :--- | :--- | :--- |
| 1 | Tennis court, 1:20 scale | Initial motor control and geometric drawing experiments |
| 2 | Football field, 1:80 scale | Improved turn control, motion calibration and field-marking routines |

The prototype runs predefined embedded movement sequences without a network connection. It uses open-loop control for straight translations and local gyroscope feedback for turns. It does **not** implement absolute localization or continuous trajectory correction.

## System design

### Functional architecture

| Subsystem | Data or command flow | Responsibility |
| :--- | :--- | :--- |
| Trajectory planning | Predefined field geometry → Arduino | Convert the desired marking into a sequence of translations and turns |
| Motion control | Arduino → L298N → left and right motor groups | Generate direction and PWM commands for the four DC motors |
| Angular feedback | MPU6050 → Arduino over I²C | Read the z-axis gyroscope and estimate angular displacement during rotation |
| User interface | Arduino → SSD1306 OLED over I²C | Display the current operation and status |
| Marking mechanism | Chassis motion → fixed side-mounted pen | Trace the robot's motion on the drawing surface |
| Power supply | Motor battery → driver → motors | Provide power to the propulsion system |

### Hardware

| Component | Quantity | Function |
| :--- | ---: | :--- |
| Arduino Uno R3 | 1 | Embedded controller |
| Arduino Sensor Shield V4.0 | 1 | Sensor and module connections |
| L298N dual H-bridge | 1 | Left/right motor-group control |
| 6 V nominal DC geared motor | 4 | Four-wheel propulsion |
| MPU6050 IMU | 1 | Angular-rate sensing |
| SSD1306 OLED, 128 × 64 | 1 | Status display |
| 4WD chassis and wheels | 1 set | Mechanical platform |
| 18650 Li-ion cells | 2 | Later motor power supply, 7.4 V nominal |
| Pen and holder | 1 | Marking mechanism |
| HC-05 Bluetooth module | 1 | Initial wireless-control experiment |
| Wiring and mounting hardware | As needed | Electrical and mechanical assembly |

The initial configuration used four AA batteries for the motors and USB power for the Arduino. A later configuration used two 18650 cells for the motor supply. The earlier power issue was suspected to be related to the supply, but voltage and current were not independently recorded.

### Electrical interface

| Arduino Uno pin | Connection | Function |
| :--- | :--- | :--- |
| D5 | L298N IN1 | Left motor group, forward |
| D6 | L298N IN2 | Left motor group, reverse |
| D10 | L298N IN3 | Right motor group, forward |
| D11 | L298N IN4 | Right motor group, reverse |
| A4 (SDA) | MPU6050 and OLED SDA | I²C data |
| A5 (SCL) | MPU6050 and OLED SCL | I²C clock |
| GND | Common ground | Signal reference |

The later firmware applies PWM to the direction inputs with the driver enable channels enabled. Verify the actual jumpers, component ratings, available current and supply configuration before powering the circuit. Motor power must not be connected to the Arduino 5 V pin.

### Software

- **Arduino C/C++:** motor control, timing, geometric sequences and gyroscope processing.
- **Wire:** I²C communication.
- **MPU6050 (Electronic Cats):** inertial sensor interface.
- **U8g2:** OLED display control.
- **Python 3:** offline analysis and visualization of experimental observations.

Bluetooth control was an early development stage and is not required by the final football-field routine.

## Motion control

### 1. Field geometry and scaling

The football routine uses a reference field of 120 × 90 m and a scale ratio of 1:80. The equivalent model distance is:

```math
d_m = \frac{100\,d_r}{S}
```

Here, $`d_r`$ is the reference distance in metres, $`S`$ is the scale denominator (80), and $`d_m`$ is the corresponding model distance in centimetres. The factor 100 converts metres to centimetres. For example, the 120 m reference length becomes 150 cm on the model.

| Element | Reference dimension | Model dimension |
| :--- | ---: | ---: |
| Field length | 120 m | 150 cm |
| Field width | 90 m | 112.5 cm |
| Half-length | 60 m | 75 cm |
| Half-width | 45 m | 56.25 cm |
| Center-circle radius | 9.15 m | 11.44 cm |

For a rectangular model with length $`L`$ and width $`W`$, the intended perimeter is:

```math
P = 2(L+W) = 2(150+112.5) = 525\ \text{cm}
```

This is the sum of the four ideal boundary segments. It describes the target geometry, not a measured distance travelled by the prototype.

### 2. Kinematic model

The four wheels are controlled as two groups: the left motor pair and the right motor pair. The platform approximately follows an ideal differential-drive model.

**Linear velocity**

```math
v = \frac{v_L + v_R}{2}
```

$`v_L`$ and $`v_R`$ are the linear velocities of the left and right sides, respectively, in cm/s. Their average gives the ideal forward velocity $`v`$. When both sides move at the same velocity, the robot ideally travels straight.

**Angular velocity**

```math
\omega \approx \frac{v_R-v_L}{b}
```

$`\omega`$ is the ideal angular velocity in rad/s, and $`b`$ is the effective separation between the left and right wheel groups in cm. A difference between the two side velocities produces a turn; equal velocities give zero ideal angular velocity.

These equations explain the movement principle. The current firmware does not measure individual wheel velocities or estimate the effective track width. Wheel slip and skid steering limit the accuracy of this model.

### 3. Linear motion calibration

**Calibrated forward speed**

During development, the robot covered a recorded distance of 130 cm in 3 seconds. Its average reference speed was calculated as:

```math
v_{\mathrm{cal}} = \frac{d_{\mathrm{cal}}}{t_{\mathrm{cal}}}
= \frac{130}{3} \approx 43.33\ \text{cm/s}
```

$`d_{\mathrm{cal}}`$ is the calibration distance in centimetres, $`t_{\mathrm{cal}}`$ is the corresponding time in seconds, and $`v_{\mathrm{cal}}`$ is the resulting average speed. This value estimates forward displacement under the calibration conditions; it is not a live speed measurement.

**Motor activation time**

```math
t_{\mathrm{ms}} = \frac{1000\,d}{v_{\mathrm{cal}}}
```

$`d`$ is the desired translation in centimetres, and $`t_{\mathrm{ms}}`$ is the motor activation time in milliseconds. The controller divides distance by the calibrated speed, then converts seconds to milliseconds for the Arduino delay.

| Target distance | Approximate activation time |
| ---: | ---: |
| 56.25 cm | 1,298 ms |
| 75 cm | 1,731 ms |
| 112.5 cm | 2,596 ms |
| 150 cm | 3,462 ms |

This is an **open-loop method**: the firmware does not measure the distance actually travelled. Friction, battery discharge, uneven motor response and wheel slip can therefore produce displacement errors.

### 4. Gyroscope-assisted rotation

Rotations use the MPU6050 z-axis gyroscope. The controller first estimates sensor bias, then integrates angular rate while turning and stops at an empirical threshold.

**Stationary gyroscope bias**

```math
\hat{b}_g = \frac{1}{N}\sum_{i=1}^{N}g_{z,i}
```

$`g_{z,i}`$ is the raw z-axis gyroscope reading at stationary sample $`i`$, $`N=200`$ is the number of calibration samples, and $`\hat{b}_g`$ is their average in raw sensor counts. Subtracting the stationary offset reduces the contribution of a constant sensor bias.

**Bias-corrected angular rate**

```math
\hat{\omega}_{z,k} = \frac{g_{z,k}-\hat{b}_g}{131}
```

$`g_{z,k}`$ is the raw z-axis sensor reading at update $`k`$. The divisor 131 is the gyroscope sensitivity in raw counts per degree per second assumed by the firmware. The result $`\hat{\omega}_{z,k}`$ is the estimated signed angular velocity in degrees per second (°/s). This conversion assumes the corresponding sensor range is configured.

**Discrete angular integration**

```math
\hat{\theta}_k = \hat{\theta}_{k-1}
+ \hat{\omega}_{z,k}\,\Delta t_k
```

$`\hat{\theta}_k`$ is the estimated angular displacement in degrees after update $`k`$, $`\hat{\theta}_{k-1}`$ is the previous estimate, and $`\Delta t_k`$ is the elapsed time in seconds between updates. Multiplying angular velocity by elapsed time estimates the incremental rotation. The angle is accumulated relative to the start of each turn rather than providing a global heading.

**Empirical stopping threshold**

```math
\theta_{\mathrm{stop}} = \theta_{\mathrm{target}} - \delta
= 90^{\circ} - 7^{\circ} = 83^{\circ}
```

$`\theta_{\mathrm{target}}`$ is the requested turn, and $`\delta`$ is a 7° empirical correction intended to compensate for overshoot after issuing the stop command. The firmware slows the motors near 78° and stops at an integrated angle of 83° for a nominal 90° turn. This threshold does not guarantee that the physical robot finishes at 90°.

| Firmware parameter | Value |
| :--- | ---: |
| Base forward PWM | 80 |
| Forward PWM, left / right | 75 / 80 |
| Reverse command, left / right | −80 / −80 |
| Fast / slow rotation PWM | 100 / 60 |
| Turn slowdown threshold | 78° |
| Nominal 90° stopping threshold | 83° |
| Post-turn pause | 500 ms |
| Gyroscope calibration samples | 200 |
| Circle command | 360° integrated rotation, PWM 100 |

The controller is threshold-based, not a PID controller. Angular feedback is local to rotation routines; it does not continuously correct heading along straight segments.

### 5. Drawing sequence and geometric limitations

The football implementation targets the perimeter, halfway line and center circle. Goal-area rectangles were removed during development because errors accumulated across consecutive movements.

A review of the current [football firmware](src/football_field/1-80FIELD.ino) reveals a geometric inconsistency: after reaching an edge midpoint, the sequence moves 75 cm inward rather than the 56.25 cm required to reach the model center. The subsequent segment also differs in orientation from the intended halfway line. Consequently, the programmed internal path should not be interpreted as a validated football-field trajectory. The actual drawn circle radius depends on the pen's offset and pivot behavior and was not measured independently.

The earlier [tennis-court implementation](src/tennis_field/tennis_field.ino) uses movement constants of 118 cm for the length, 41 cm for the singles width, 20 cm for the corridor, 27 cm for the baseline segment and 32 cm for the net segment. These are firmware movement parameters, not independently validated court dimensions.

## Experimental evaluation

### 1. Rotation experiment

Ten reported readings for nominal 90° rotations were preserved in the [football module's development notes](src/football_field/README.md). The observations are retained in the [experimental dataset](experiments/data/rotation_trials.csv); the following figure is plotted directly from that CSV.

<p align="center">
  <img src="images/readme/rotation_accuracy.png" alt="Ten reported rotation angles ranging from 87 to 98 degrees, compared with the requested 90 degrees" width="760">
</p>

*Figure 2. Reported angles in recorded trial order. The dashed line represents the requested 90° rotation.*

| Trial | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Reported angle (°) | 92 | 95 | 93 | 98 | 96 | 98 | 95 | 92 | 87 | 89 |
| Signed error (°) | +2 | +5 | +3 | +8 | +6 | +8 | +5 | +2 | −3 | −1 |

The independent measurement method, test surface, turn directions and calibration conditions were not preserved. Accordingly, these readings provide a preliminary assessment rather than an independently validated ground-truth accuracy benchmark.

### 2. Evaluation metrics

In the following equations, $`n=10`$ is the number of observations, $`\theta_i`$ is the reported angle for trial $`i`$, and $`\theta_{\mathrm{ref}}=90^{\circ}`$ is the requested angle.

**Signed angular error**

```math
e_i = \theta_i - \theta_{\mathrm{ref}}
```

$`e_i`$ is the difference between the observed and target angle. A positive error indicates an overshoot and a negative error indicates an undershoot. For instance, a reported angle of 95° corresponds to a signed error of +5°.

**Mean reported angle**

```math
\bar{\theta} = \frac{1}{n}\sum_{i=1}^{n}\theta_i
= 93.50^{\circ}
```

$`\bar{\theta}`$ is the average of all ten reported angles. It summarizes the central tendency of the observations.

**Mean signed error (bias)**

```math
\mathrm{Bias} = \frac{1}{n}\sum_{i=1}^{n}e_i
= +3.50^{\circ}
```

Bias identifies systematic overestimation or underestimation relative to the target. The positive value suggests that the recorded turns tended to overshoot 90°.

**Mean absolute error (MAE)**

```math
\mathrm{MAE} = \frac{1}{n}\sum_{i=1}^{n}|e_i|
= 4.30^{\circ}
```

MAE gives the average magnitude of angular error, regardless of its direction. Unlike signed bias, it does not allow positive and negative deviations to cancel out.

**Root mean square error (RMSE)**

```math
\mathrm{RMSE} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}e_i^2}
\approx 4.91^{\circ}
```

RMSE squares each error before averaging, giving greater weight to large deviations. The square root returns the result to degrees. It highlights the influence of the larger turn errors.

**Sample standard deviation**

```math
s_{\theta} = \sqrt{\frac{\sum_{i=1}^{n}(\theta_i-\bar{\theta})^2}{n-1}}
\approx 3.63^{\circ}
```

$`s_{\theta}`$ measures the dispersion of the readings around their own mean. The divisor $`n-1`$ is used for sample standard deviation. A smaller value indicates greater repeatability under comparable conditions; it does not necessarily imply a more accurate mean rotation.

### 3. Results and interpretation

| Indicator | Result |
| :--- | ---: |
| Number of reported trials | 10 |
| Target angle | 90° |
| Mean reported angle | 93.50° |
| Signed bias | +3.50° |
| Mean absolute error | 4.30° |
| Root mean square error | 4.91° |
| Sample standard deviation | 3.63° |
| Minimum / maximum angle | 87° / 98° |
| Maximum absolute error | 8° |
| Within ±2° of target | 3/10 (30%) |
| Overshoots / undershoots | 8 / 2 |

The recorded observations indicate a tendency toward overshoot and measurable variation between trials. Such angular deviations can affect the direction of subsequent straight segments and contribute to rectangle-closure errors. However, positional tracking data are not available to quantify that propagation.

### 4. Other evaluation indicators

| Indicator | Available evidence |
| :--- | :--- |
| Forward speed | 130 cm in 3 s; calibrated average of 43.33 cm/s |
| Accumulated distance deviation | Approximately 5–15 cm, noted during development; no retained coordinates |
| Rectangle closure | Visually incomplete; quantitative closure-error trials not retained |
| Geometric model perimeter | 525 cm, calculated from the specified dimensions |
| Scheduled perimeter translation | 12.116 s, calculated from programmed delays |
| Scheduled total translation | 17.741 s including reverse motion, calculated from delays |
| Complete execution time | Not recorded |
| Total hardware purchase cost | Not recorded |

The scheduled durations exclude rotation time, pauses, display updates and other overhead. They are not measured execution times. Full trajectory accuracy, independently measured rectangle repeatability and cost-effectiveness remain unverified; low cost is a design objective rather than a demonstrated comparative result.

## Getting started

### Repository structure

```text
4WD-Field-Tracer/
├── src/
│   ├── football_field/         # 1:80 football implementation and notes
│   └── tennis_field/           # 1:20 tennis implementation
├── tests/                      # Rotation and Bluetooth experiments
├── experiments/
│   ├── data/
│   │   └── rotation_trials.csv
│   ├── analyze_rotations.py
│   └── plot_rotations.py
├── images/
│   └── readme/
│       ├── prototype.jpg
│       └── rotation_accuracy.png
└── README.md
```

### Run the embedded implementation

1. Clone the repository:

   ```bash
   git clone https://github.com/OmaimaHamza/4WD-Field-Tracer.git
   cd 4WD-Field-Tracer
   ```

2. Install the Arduino IDE and the **MPU6050 (Electronic Cats)** and **U8g2** libraries.
3. With power disconnected, connect the hardware according to the pin assignments and verify a suitable protected power supply and common ground.
4. Open [1-80FIELD.ino](src/football_field/1-80FIELD.ino). If requested by the IDE, place the sketch in a folder named `1-80FIELD`.
5. Select Arduino Uno and the appropriate serial port, then compile and upload.
6. Keep the robot stationary during startup calibration. Test with the pen removed on a clear surface before attempting a drawing.

Supervise operation and keep a means of disconnecting motor power. The firmware does not implement obstacle detection, turn timeouts or active pen lifting.

### Reproduce the experimental results

The numerical analysis requires Python 3 and no third-party package:

```bash
python experiments/analyze_rotations.py
```

To regenerate Figure 2:

```bash
python -m pip install matplotlib
python experiments/plot_rotations.py
```

Both scripts read the preserved CSV rather than using simulated observations.

### Source files

| File | Description |
| :--- | :--- |
| [Football sketch](src/football_field/1-80FIELD.ino) | Football-field sequence and motion controller |
| [Football development notes](src/football_field/README.md) | Calibration and experimental observations |
| [Tennis sketch](src/tennis_field/tennis_field.ino) | Initial tennis-court marking implementation |
| [Tennis drawing logic](src/tennis_field/tennis_drawing.cpp) | Geometric movement functions |
| [90° rotation test](tests/90degree.ino) | Angular-motion test |
| [Bluetooth test](tests/bluetooth_test.ino) | Early wireless-control experiment |

## Research and future work

The contribution of this project is the integration of a low-cost physical robotic platform, embedded geometric drawing routines, time-calibrated translations and gyroscope-assisted turning, alongside reproducible analysis of the preserved angular observations.

### Limitations and proposed developments

| Current limitation | Proposed improvement |
| :--- | :--- |
| Motor timing without distance feedback | Wheel encoders and closed-loop speed/distance control |
| Angular drift and overshoot | Improved heading controller and sensor fusion |
| No absolute position estimate | Camera-based or suitable external localization |
| Inconsistent internal geometry | Waypoint-based planning and trajectory validation |
| Fixed marking pen | Actuated pen-lift mechanism |
| No turn timeout or obstacle detection | Timeout, emergency stop and obstacle detection |
| Limited experimental documentation | Independent measurements, repeated trials and recorded test conditions |

A follow-up evaluation should measure lateral and endpoint errors for repeated straight lines, clockwise and counterclockwise turn errors, rectangle closure and circle-radius error. Complete run time, battery condition, test surface and component prices should also be recorded.

### Scientific manuscript

*Design and Implementation of a Low-Cost Four-Wheel-Drive Robotic System for Automated Sports Field Marking.*

Research manuscript in preparation, based on the implemented prototype and available experimental records. No peer-reviewed publication is claimed.

