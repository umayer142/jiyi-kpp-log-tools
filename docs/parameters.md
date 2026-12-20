# `Assistant_k++` screen fields → parameters

The K++ configuration software hides the real parameter names behind friendly
labels. This table maps what you see on screen to the underlying
ArduPilot-style parameter, as observed from logs and live sessions. Items
marked *(inferred)* are best-guess and not yet confirmed.

| Screen (tab → field) | Parameter(s) | Notes |
|---|---|---|
| Config → **Speed Damp** | `ANGLE_MAX` | e.g. value 15 → `ANGLE_MAX 1500` → 15° max tilt |
| Config → Max Asc.V / Max Des.V | `PILOT_VELZ_UP` / `PILOT_VELZ_DOWN` | cm/s |
| Config → Max Speed | `WPNAV_LOIT_SPEED` *(inferred)* | |
| Install → IMU Location | `NAV_IMU_POS_X/Y/Z` | cm; X fwd, Y right, Z down |
| Power → Base Gain | `GAIN_BASIC_R_PI / R_D / P_PI / P_D / YAW / THR` | |
| Adv → Adv Gain | `GAIN_CONTROL_*`, `GAIN_VEL_XY/Z`, `GAIN_SEN_ATT`, `GAIN_PERFORMANCE` | |
| RC → Flight Mode | `FLTMODE1..6` | e.g. `5,5,2,2,23,23` → Loiter(5)=Manual, AltHold(2)=ATT, 23=AB |
| Protect → Alarm Volt | `FS_BATT_WARNING` / `FS_BATT_VOLTAGE` (+ `FS_BATT_ENABLE`) | |
| Protect → Calibrate Volt | `BATT_VOLT_MULT` | |
| Protect → Return | `CH6_OPT` (4 = RTL), `RTL_ALT` (cm), `LAND_SPEED` | |
| Output → Fence | `FENCE_ENABLE / ALT_MAX / RADIUS / ACTION` | |
| Power → Motor Idle | `MOT_SPIN_ARMED` *(inferred)* | |
| Sensor → Compass calibrate | `NAV_COMP_OFS_X/Y/Z` | |

## Reading parameters from a log

Parameters are stored in `PARM` messages. To export them:

```bash
python ../python/jiyi_log.py YOUR_LOG.bin --csv PARM -o params.csv
```

## A note on excluded parameters

The FC also exposes vendor-specific parameters related to licensing and
geofence / no-fly behaviour. This project **does not document, read, or
modify** those, on purpose. Changing flight-safety or geofence parameters can
be dangerous and is illegal in most jurisdictions — don't.
