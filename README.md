# Sound Hunting Robot | DA480 · Group 6 · M3

[Report](M3_Report.pdf) · [Webots video](M3_Webots.mp4) · [Circuit](diagrams/wiring.pdf) · [Flowchart](diagrams/flow.pdf) · [Parts photographs](evidence/parts) · [Sources and AI use](docs/SOURCES.md)

[Firmware](firmware/SoundHunting/SoundHunting.ino) · [Decision logic](firmware/SoundHunting/control.h) · [Cycle log](evidence/simulation/m3_trace.csv) · [Webots controller](webots/controllers/sound_hunter/sound_hunter.py)

The ESP32 controller compares left, front and right sound levels and commands two wheels. A separate range measurement can stop motion. The photos show loose parts. The results below come from Webots with synthetic acoustic inputs.

Six matched starts produced 2/6 baseline and 6/6 tuned successes. [Trial table](evidence/simulation/m3_trials.csv) · [Chart](evidence/simulation/webots_m3_results.png)

## What improved

Four baseline trials timed out. The tuned controller turned less often, with 187 of 941 decisions spent turning compared with 707 of 1,355 before tuning. [Compare all 12 runs](evidence/simulation/steering_comparison.csv). The physical target of 8/10 successful approaches remains untested.

![Webots success rates and elapsed times](evidence/simulation/webots_m3_results.png)

## Reproduce the simulation

Open [the world](webots/worlds/m3.wbt) in Webots R2025a and run with Python 3.10+ configured. Work in a copy because each run rewrites its CSV files. The demo world records a separate movie at 4x speed. The included video plays at approximately simulation speed. Demo repeats are excluded from the results.

Run from the project root with Python and g++ on PATH.

```sh
python tools/audit_webots.py
python tools/compare_steering.py
g++ -std=c++17 tests/test_control.cpp -o test_control.exe
./test_control.exe
python tests/check_parity.py
```

## Firmware

Review [pin assignments](docs/PINOUT.md) before assembly. The diagram assumes three analog MAX4466 modules. Verify the pictured board's actual analog output, gain and voltage compatibility before use. The firmware defaults to baseline. Select DOIT ESP32 DEVKIT V1 with Arduino ESP32 3.x.

```sh
arduino-cli compile --fqbn esp32:esp32:esp32doit-devkit-v1 firmware/SoundHunting
python -m pip install -r requirements.txt
python tools/record_serial.py --port COM5 --output evidence/physical/run01.csv --seconds 90
```

Use the connected serial port in place of COM5. [Verification record](evidence/software/checks.txt).

## Analysis

The independent kinematic model and physical trials use separate files. The physical trial template has zero observations. Record one row per real attempt including failures. Link each row to the raw serial trace and video.

```sh
python tools/simulate.py
python tools/analyze_trials.py evidence/simulation/kinematic_trials.csv --kind simulation --out evidence/simulation/analysis
python tools/analyze_trials.py evidence/physical/trials.csv --kind physical --out evidence/physical/analysis
```
