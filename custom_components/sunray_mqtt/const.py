"""Constants for the Ardumower Sunray MQTT integration."""

DOMAIN = "sunray_mqtt"

# Config entry keys
CONF_TOPIC_PREFIX = "topic_prefix"

# Default values
DEFAULT_TOPIC_PREFIX = "robot1"

# ── MQTT topic suffixes ──────────────────────────────────────────────────────
# All topics are prefixed with {prefix}/ where prefix is the robot's
# MQTT_TOPIC_PREFIX from config.h (default: "robot1")

TOPIC_CMD              = "{prefix}/cmd"

TOPIC_OP               = "{prefix}/op"
TOPIC_PROGRESS         = "{prefix}/progress"

# GPS
TOPIC_GPS_POS          = "{prefix}/gps/pos"        # "relN, relE" combined string
TOPIC_GPS_TOW          = "{prefix}/gps/tow"        # GPS time-of-week (ms)
TOPIC_GPS_SOL          = "{prefix}/gps/sol"        # solution type string
TOPIC_GPS_LAT          = "{prefix}/gps/lat"
TOPIC_GPS_LON          = "{prefix}/gps/lon"
TOPIC_GPS_HEIGHT       = "{prefix}/gps/height"     # meters
TOPIC_GPS_REL_NORTH    = "{prefix}/gps/relNorth"   # meters
TOPIC_GPS_REL_EAST     = "{prefix}/gps/relEast"    # meters
TOPIC_GPS_REL_DIST     = "{prefix}/gps/relDist"    # metres (vertical/depth, rarely used)
TOPIC_GPS_GROUND_SPEED = "{prefix}/gps/groundSpeed"  # m/s
TOPIC_GPS_ACCURACY     = "{prefix}/gps/accuracy"   # meters
TOPIC_GPS_AGE_DGPS     = "{prefix}/gps/ageDGPS"    # seconds

# Power
TOPIC_BAT_VOLTAGE      = "{prefix}/power/battery/voltage"           # V
TOPIC_MOT_CURRENT      = "{prefix}/power/motor/current"             # A
TOPIC_CHG_VOLTAGE      = "{prefix}/power/battery/charging/voltage"  # V
TOPIC_CHG_CURRENT      = "{prefix}/power/battery/charging/current"  # A

# Map / Position
TOPIC_MAP_POS_X        = "{prefix}/map/pos/X"           # meters East
TOPIC_MAP_POS_Y        = "{prefix}/map/pos/Y"           # meters North
TOPIC_MAP_POS_DIR      = "{prefix}/map/pos/Dir"         # radians
TOPIC_MAP_TARGET_X     = "{prefix}/map/targetPoint/X"   # meters East
TOPIC_MAP_TARGET_Y     = "{prefix}/map/targetPoint/Y"   # meters North

# Statistics
TOPIC_STAT_IDLE_DURATION         = "{prefix}/stats/idleDuration"
TOPIC_STAT_CHARGE_DURATION       = "{prefix}/stats/chargeDuration"
TOPIC_STAT_MOW_DURATION          = "{prefix}/stats/mow/totalDuration"
TOPIC_STAT_MOW_INVALID_DURATION  = "{prefix}/stats/mow/invalidDuration"
TOPIC_STAT_MOW_FLOAT_DURATION    = "{prefix}/stats/mow/floatDuration"
TOPIC_STAT_MOW_FIX_DURATION      = "{prefix}/stats/mow/fixDuration"
TOPIC_STAT_FLOAT_TO_FIX          = "{prefix}/stats/mow/floatToFixRecoveries"
TOPIC_STAT_OBSTACLES             = "{prefix}/stats/mow/obstacles"
TOPIC_STAT_GPS_MOTION_TIMEOUTS   = "{prefix}/stats/mow/gpsMotionTimeouts"
TOPIC_STAT_BUMPER_EVENTS         = "{prefix}/stats/mow/bumperEvents"
TOPIC_STAT_SONAR_EVENTS          = "{prefix}/stats/mow/sonarEvents"
TOPIC_STAT_LIFT_EVENTS           = "{prefix}/stats/mow/liftEvents"
TOPIC_STAT_MAX_DGPS_AGE          = "{prefix}/stats/mow/maxDgpsAge"
TOPIC_STAT_DISTANCE              = "{prefix}/stats/mow/distanceTraveled"
TOPIC_STAT_GPS_RECOVERIES        = "{prefix}/stats/mow/invalidRecoveries"
TOPIC_STAT_IMU_RECOVERIES        = "{prefix}/stats/imuRecoveries"
TOPIC_STAT_GPS_JUMPS             = "{prefix}/stats/gpsJumps"
TOPIC_STAT_TEMP_MIN              = "{prefix}/stats/tempMin"
TOPIC_STAT_TEMP_MAX              = "{prefix}/stats/tempMax"
TOPIC_STAT_TEMP_CUR              = "{prefix}/stats/curTemp"

# ── Command payloads ─────────────────────────────────────────────────────────
# Published to {prefix}/cmd

CMD_START = "start"   # → OP_MOW
CMD_DOCK  = "dock"    # → OP_DOCK
CMD_STOP  = "stop"    # → OP_IDLE

# ── Op-string → LawnMowerActivity mapping ────────────────────────────────────
# Keys are the exact strings published on {prefix}/op by the Sunray firmware
# (derived from Op::name() in each Op subclass).

from homeassistant.components.lawn_mower import LawnMowerActivity  # noqa: E402

OP_TO_ACTIVITY: dict[str, LawnMowerActivity] = {
    # Active mowing
    "Mow":                   LawnMowerActivity.MOWING,
    "EscapeReverse":         LawnMowerActivity.MOWING,
    "EscapeForward":         LawnMowerActivity.MOWING,

    # Returning to dock
    "Dock":                  LawnMowerActivity.RETURNING,

    # Docked / charging
    "Charge":                LawnMowerActivity.DOCKED,

    # Paused / waiting states
    "Idle":                  LawnMowerActivity.PAUSED,   # refined: DOCKED if charger present
    "GpsWaitFix":            LawnMowerActivity.PAUSED,
    "GpsWaitFloat":          LawnMowerActivity.PAUSED,
    "GpsRebootRecovery":     LawnMowerActivity.PAUSED,
    "ImuCalibration":        LawnMowerActivity.PAUSED,
    "Relocalization":        LawnMowerActivity.PAUSED,

    # Error / needs attention
    "Error":                 LawnMowerActivity.ERROR,
    "KidnapWait":            LawnMowerActivity.ERROR,
}
