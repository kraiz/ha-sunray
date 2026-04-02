"""Sensor entities for Ardumower Sunray MQTT telemetry."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from homeassistant.components import mqtt
from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import (
    DEGREE,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfLength,
    UnitOfSpeed,
    UnitOfTemperature,
    UnitOfTime,
    PERCENTAGE,
)
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    CONF_TOPIC_PREFIX,
    TOPIC_PROGRESS,
    TOPIC_GPS_SOL,
    TOPIC_GPS_LAT,
    TOPIC_GPS_LON,
    TOPIC_GPS_HEIGHT,
    TOPIC_GPS_REL_NORTH,
    TOPIC_GPS_REL_EAST,
    TOPIC_GPS_REL_DIST,
    TOPIC_GPS_GROUND_SPEED,
    TOPIC_GPS_ACCURACY,
    TOPIC_GPS_AGE_DGPS,
    TOPIC_BAT_VOLTAGE,
    TOPIC_MOT_CURRENT,
    TOPIC_CHG_VOLTAGE,
    TOPIC_CHG_CURRENT,
    TOPIC_MAP_POS_X,
    TOPIC_MAP_POS_Y,
    TOPIC_MAP_POS_DIR,
    TOPIC_MAP_TARGET_X,
    TOPIC_MAP_TARGET_Y,
    TOPIC_STAT_IDLE_DURATION,
    TOPIC_STAT_CHARGE_DURATION,
    TOPIC_STAT_MOW_DURATION,
    TOPIC_STAT_MOW_INVALID_DURATION,
    TOPIC_STAT_MOW_FLOAT_DURATION,
    TOPIC_STAT_MOW_FIX_DURATION,
    TOPIC_STAT_FLOAT_TO_FIX,
    TOPIC_STAT_DISTANCE,
    TOPIC_STAT_OBSTACLES,
    TOPIC_STAT_GPS_MOTION_TIMEOUTS,
    TOPIC_STAT_BUMPER_EVENTS,
    TOPIC_STAT_SONAR_EVENTS,
    TOPIC_STAT_LIFT_EVENTS,
    TOPIC_STAT_MAX_DGPS_AGE,
    TOPIC_STAT_GPS_RECOVERIES,
    TOPIC_STAT_IMU_RECOVERIES,
    TOPIC_STAT_GPS_JUMPS,
    TOPIC_STAT_TEMP_MIN,
    TOPIC_STAT_TEMP_MAX,
    TOPIC_STAT_TEMP_CUR,
)


@dataclass(frozen=True, kw_only=True)
class SunraySensorDescription(SensorEntityDescription):
    """Extend SensorEntityDescription with the MQTT topic template."""

    topic: str
    value_fn: Callable[[str], str | float | int | None] = field(
        default=lambda v: v
    )


def _float(v: str) -> float | None:
    try:
        return float(v)
    except (ValueError, TypeError):
        return None


def _int(v: str) -> int | None:
    try:
        return int(v)
    except (ValueError, TypeError):
        return None


SENSOR_DESCRIPTIONS: tuple[SunraySensorDescription, ...] = (
    # ── Mowing progress ──────────────────────────────────────────────────────
    SunraySensorDescription(
        key="progress",
        name="Mowing Progress",
        topic=TOPIC_PROGRESS,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:percent",
        value_fn=_int,
    ),
    # ── GPS ──────────────────────────────────────────────────────────────────
    SunraySensorDescription(
        key="gps_solution",
        name="GPS Solution",
        topic=TOPIC_GPS_SOL,
        icon="mdi:crosshairs-gps",
        # plain string: "no solution" / "float" / "fixed"
    ),
    SunraySensorDescription(
        key="gps_latitude",
        name="GPS Latitude",
        topic=TOPIC_GPS_LAT,
        native_unit_of_measurement=DEGREE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:latitude",
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_longitude",
        name="GPS Longitude",
        topic=TOPIC_GPS_LON,
        native_unit_of_measurement=DEGREE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:longitude",
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_height",
        name="GPS Height",
        topic=TOPIC_GPS_HEIGHT,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_rel_north",
        name="GPS Relative North",
        topic=TOPIC_GPS_REL_NORTH,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_rel_east",
        name="GPS Relative East",
        topic=TOPIC_GPS_REL_EAST,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_rel_dist",
        name="GPS Relative Distance",
        topic=TOPIC_GPS_REL_DIST,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_ground_speed",
        name="GPS Ground Speed",
        topic=TOPIC_GPS_GROUND_SPEED,
        native_unit_of_measurement=UnitOfSpeed.METERS_PER_SECOND,
        device_class=SensorDeviceClass.SPEED,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_accuracy",
        name="GPS Accuracy",
        topic=TOPIC_GPS_ACCURACY,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:crosshairs",
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="gps_age_dgps",
        name="DGPS Age",
        topic=TOPIC_GPS_AGE_DGPS,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    # ── Power ────────────────────────────────────────────────────────────────
    SunraySensorDescription(
        key="battery_voltage",
        name="Battery Voltage",
        topic=TOPIC_BAT_VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="motor_current",
        name="Motor Current",
        topic=TOPIC_MOT_CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="charging_voltage",
        name="Charging Voltage",
        topic=TOPIC_CHG_VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        device_class=SensorDeviceClass.VOLTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="charging_current",
        name="Charging Current",
        topic=TOPIC_CHG_CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        device_class=SensorDeviceClass.CURRENT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    # ── Map / Position ───────────────────────────────────────────────────────
    SunraySensorDescription(
        key="pos_x",
        name="Position X (East)",
        topic=TOPIC_MAP_POS_X,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="pos_y",
        name="Position Y (North)",
        topic=TOPIC_MAP_POS_Y,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="pos_dir",
        name="Heading",
        topic=TOPIC_MAP_POS_DIR,
        native_unit_of_measurement="rad",
        state_class=SensorStateClass.MEASUREMENT,
        icon="mdi:compass",
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="target_x",
        name="Target X (East)",
        topic=TOPIC_MAP_TARGET_X,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="target_y",
        name="Target Y (North)",
        topic=TOPIC_MAP_TARGET_Y,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    # ── Statistics — durations ───────────────────────────────────────────────
    SunraySensorDescription(
        key="stat_idle_duration",
        name="Idle Duration",
        topic=TOPIC_STAT_IDLE_DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_charge_duration",
        name="Charge Duration",
        topic=TOPIC_STAT_CHARGE_DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_mow_duration",
        name="Mow Duration",
        topic=TOPIC_STAT_MOW_DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_mow_invalid_duration",
        name="Mow Invalid GPS Duration",
        topic=TOPIC_STAT_MOW_INVALID_DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_mow_float_duration",
        name="Mow Float GPS Duration",
        topic=TOPIC_STAT_MOW_FLOAT_DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_mow_fix_duration",
        name="Mow Fix GPS Duration",
        topic=TOPIC_STAT_MOW_FIX_DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.TOTAL_INCREASING,
        entity_registry_enabled_default=False,
        value_fn=_int,
    ),
    # ── Statistics — distances ───────────────────────────────────────────────
    SunraySensorDescription(
        key="stat_distance",
        name="Distance Traveled",
        topic=TOPIC_STAT_DISTANCE,
        native_unit_of_measurement=UnitOfLength.METERS,
        device_class=SensorDeviceClass.DISTANCE,
        state_class=SensorStateClass.TOTAL_INCREASING,
        value_fn=_float,
    ),
    # ── Statistics — counts ──────────────────────────────────────────────────
    SunraySensorDescription(
        key="stat_obstacles",
        name="Obstacle Count",
        topic=TOPIC_STAT_OBSTACLES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:alert-circle-outline",
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_gps_recoveries",
        name="GPS Recovery Count",
        topic=TOPIC_STAT_GPS_RECOVERIES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:satellite-variant",
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_float_to_fix",
        name="GPS Float-to-Fix Recoveries",
        topic=TOPIC_STAT_FLOAT_TO_FIX,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:satellite-uplink",
        entity_registry_enabled_default=False,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_gps_motion_timeouts",
        name="GPS Motion Timeouts",
        topic=TOPIC_STAT_GPS_MOTION_TIMEOUTS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:timer-off-outline",
        entity_registry_enabled_default=False,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_bumper_events",
        name="Bumper Events",
        topic=TOPIC_STAT_BUMPER_EVENTS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:car-brake-alert",
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_sonar_events",
        name="Sonar Events",
        topic=TOPIC_STAT_SONAR_EVENTS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:radiology-box-outline",
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_lift_events",
        name="Lift Events",
        topic=TOPIC_STAT_LIFT_EVENTS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:hand-okay",
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_imu_recoveries",
        name="IMU Recoveries",
        topic=TOPIC_STAT_IMU_RECOVERIES,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:rotate-3d-variant",
        entity_registry_enabled_default=False,
        value_fn=_int,
    ),
    SunraySensorDescription(
        key="stat_gps_jumps",
        name="GPS Jumps",
        topic=TOPIC_STAT_GPS_JUMPS,
        state_class=SensorStateClass.TOTAL_INCREASING,
        icon="mdi:map-marker-alert",
        entity_registry_enabled_default=False,
        value_fn=_int,
    ),
    # ── Statistics — DGPS quality ────────────────────────────────────────────
    SunraySensorDescription(
        key="stat_max_dgps_age",
        name="Max DGPS Age",
        topic=TOPIC_STAT_MAX_DGPS_AGE,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        device_class=SensorDeviceClass.DURATION,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_float,
    ),
    # ── Temperature ──────────────────────────────────────────────────────────
    SunraySensorDescription(
        key="stat_temp_cur",
        name="Temperature",
        topic=TOPIC_STAT_TEMP_CUR,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="stat_temp_min",
        name="Min Temperature",
        topic=TOPIC_STAT_TEMP_MIN,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_float,
    ),
    SunraySensorDescription(
        key="stat_temp_max",
        name="Max Temperature",
        topic=TOPIC_STAT_TEMP_MAX,
        native_unit_of_measurement=UnitOfTemperature.CELSIUS,
        device_class=SensorDeviceClass.TEMPERATURE,
        state_class=SensorStateClass.MEASUREMENT,
        entity_registry_enabled_default=False,
        value_fn=_float,
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Sunray MQTT sensors."""
    prefix = entry.data[CONF_TOPIC_PREFIX]
    device_info = DeviceInfo(
        identifiers={(DOMAIN, prefix)},
        name=f"Sunray {prefix}",
        manufacturer="Ardumower",
        model="Sunray",
    )
    entities = [
        SunrayMqttSensor(hass, entry, prefix, desc, device_info)
        for desc in SENSOR_DESCRIPTIONS
    ]
    async_add_entities(entities)


class SunrayMqttSensor(SensorEntity):
    """A single telemetry sensor sourced from Sunray MQTT."""

    _attr_has_entity_name = True

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        prefix: str,
        description: SunraySensorDescription,
        device_info: DeviceInfo,
    ) -> None:
        self.hass = hass
        self._entry = entry
        self._prefix = prefix
        self.entity_description = description
        self._attr_unique_id = f"{prefix}_{description.key}"
        self._attr_device_info = device_info
        self._attr_native_value = None

    async def async_added_to_hass(self) -> None:
        topic = self.entity_description.topic.format(prefix=self._prefix)
        unsubscribe = await mqtt.async_subscribe(
            self.hass, topic, self._on_message
        )
        self._entry.async_on_unload(unsubscribe)

    @callback
    def _on_message(self, msg: mqtt.ReceiveMessage) -> None:
        raw = msg.payload.strip()
        self._attr_native_value = self.entity_description.value_fn(raw)
        self.async_write_ha_state()
