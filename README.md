# ha-sunray — Ardumower Sunray MQTT Integration for Home Assistant

A Home Assistant custom integration that connects an [Ardumower Sunray](https://github.com/Ardumower/Sunray) robot mower via MQTT.  
Installable through [HACS](https://hacs.xyz).

## Features

- **Lawn Mower entity** — exposes the Sunray as a standard HA `lawn_mower` entity
  - States: `mowing`, `returning`, `docked`, `paused`, `error`
  - Services: `lawn_mower.start_mowing`, `lawn_mower.pause`, `lawn_mower.dock`
- **Sensor entities** (40+) for all telemetry published by the firmware:
  - GPS: solution type, latitude, longitude, height, relative N/E position, ground speed, accuracy, DGPS age
  - Power: battery voltage, motor current, charging voltage, charging current
  - Map/position: X (East), Y (North), heading (radians), target X/Y
  - Statistics: mow/charge/idle durations, distance traveled, obstacle and recovery counts, temperature, GPS jumps, IMU recoveries, …
- **Device tracker** entity — shows the robot on the HA map using GPS lat/lon
- Local push (no polling) — updates arrive in real-time via MQTT subscriptions
- Multi-robot: add one config entry per MQTT topic prefix

## Requirements

- Home Assistant ≥ 2024.1
- The [MQTT integration](https://www.home-assistant.io/integrations/mqtt/) must be configured
- Sunray firmware with MQTT enabled (`ENABLE_MQTT`, `MQTT_SERVER`, `MQTT_TOPIC_PREFIX` set in `config.h`)

## Installation via HACS

1. In HACS → Integrations, click **+ Explore & Download Repositories**
2. Search for **Ardumower Sunray** and click **Download**
3. Restart Home Assistant
4. Go to **Settings → Integrations → Add Integration → Ardumower Sunray (MQTT)**
5. Enter the `MQTT_TOPIC_PREFIX` from your robot's `config.h` (default: `robot1`)

## Manual Installation

Copy the `custom_components/sunray_mqtt/` folder into your Home Assistant
`config/custom_components/` directory, restart, then add the integration via the UI.

## MQTT Topics

The integration subscribes (and publishes) using the prefix you enter during setup.  
With the default prefix `robot1`:

| Topic | Direction | Description |
|---|---|---|
| `robot1/op` | subscribe | Current operation string (`Idle`, `Mow`, `Dock`, `Charge`, …) |
| `robot1/progress` | subscribe | Mowing progress 0–100 % |
| `robot1/gps/sol` | subscribe | GPS solution type (`no solution`, `float`, `fixed`) |
| `robot1/gps/lat` | subscribe | Latitude (°) |
| `robot1/gps/lon` | subscribe | Longitude (°) |
| `robot1/gps/relNorth` | subscribe | Relative North from base (m) |
| `robot1/gps/relEast` | subscribe | Relative East from base (m) |
| `robot1/gps/groundSpeed` | subscribe | Ground speed (m/s) |
| `robot1/gps/accuracy` | subscribe | Position accuracy (m) |
| `robot1/gps/ageDGPS` | subscribe | DGPS correction age (s) |
| `robot1/power/battery/voltage` | subscribe | Battery voltage (V) |
| `robot1/power/motor/current` | subscribe | Motor current (A) |
| `robot1/power/battery/charging/voltage` | subscribe | Charger voltage (V) |
| `robot1/power/battery/charging/current` | subscribe | Charging current (A) |
| `robot1/map/pos/X` | subscribe | Robot X position East (m) |
| `robot1/map/pos/Y` | subscribe | Robot Y position North (m) |
| `robot1/map/pos/Dir` | subscribe | Robot heading (rad) |
| `robot1/stats/…` | subscribe | Various cumulative statistics |
| `robot1/cmd` | **publish** | `start` / `dock` / `stop` |

## License

MIT
