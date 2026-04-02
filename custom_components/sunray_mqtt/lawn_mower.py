"""Lawn mower entity for Ardumower Sunray MQTT."""
from __future__ import annotations

import logging

from homeassistant.components import mqtt
from homeassistant.components.lawn_mower import (
    LawnMowerActivity,
    LawnMowerEntity,
    LawnMowerEntityFeature,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.device_registry import DeviceInfo

from .const import (
    DOMAIN,
    CONF_TOPIC_PREFIX,
    CMD_START,
    CMD_DOCK,
    CMD_STOP,
    TOPIC_CMD,
    TOPIC_OP,
    TOPIC_PROGRESS,
    TOPIC_BAT_VOLTAGE,
    TOPIC_CHG_VOLTAGE,
    TOPIC_CHG_CURRENT,
    OP_TO_ACTIVITY,
)

_LOGGER = logging.getLogger(__name__)

_FEATURES = (
    LawnMowerEntityFeature.START_MOWING
    | LawnMowerEntityFeature.PAUSE
    | LawnMowerEntityFeature.DOCK
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Sunray lawn mower entity."""
    prefix = entry.data[CONF_TOPIC_PREFIX]
    async_add_entities([SunrayMqttLawnMower(hass, entry, prefix)])


class SunrayMqttLawnMower(LawnMowerEntity):
    """Representation of an Ardumower Sunray robot mower via MQTT."""

    _attr_has_entity_name = True
    _attr_name = None          # Use device name as entity name
    _attr_supported_features = _FEATURES

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        prefix: str,
    ) -> None:
        self.hass = hass
        self._entry = entry
        self._prefix = prefix

        self._attr_unique_id = f"{prefix}_lawn_mower"
        self._attr_activity: LawnMowerActivity | None = None

        # Raw values tracked for attribute exposure and docked-detection
        self._op_text: str | None = None
        self._progress: int | None = None
        self._battery_voltage: float | None = None
        self._charging_voltage: float | None = None
        self._charging_current: float | None = None

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, prefix)},
            name=f"Sunray {prefix}",
            manufacturer="Ardumower",
            model="Sunray",
        )

    # ── Lifecycle ────────────────────────────────────────────────────────────

    async def async_added_to_hass(self) -> None:
        """Subscribe to MQTT topics when entity is added."""
        await self._subscribe(TOPIC_OP.format(prefix=self._prefix), self._on_op)
        await self._subscribe(TOPIC_PROGRESS.format(prefix=self._prefix), self._on_progress)
        await self._subscribe(TOPIC_BAT_VOLTAGE.format(prefix=self._prefix), self._on_bat_voltage)
        await self._subscribe(TOPIC_CHG_VOLTAGE.format(prefix=self._prefix), self._on_chg_voltage)
        await self._subscribe(TOPIC_CHG_CURRENT.format(prefix=self._prefix), self._on_chg_current)

    async def _subscribe(self, topic: str, handler) -> None:
        """Helper: subscribe and auto-unsubscribe on unload."""
        unsubscribe = await mqtt.async_subscribe(self.hass, topic, handler)
        self._entry.async_on_unload(unsubscribe)

    # ── Internal state helpers ───────────────────────────────────────────────

    def _compute_activity(self) -> LawnMowerActivity | None:
        """Derive the current LawnMowerActivity from op text and charger state."""
        if self._op_text is None:
            return None
        activity = OP_TO_ACTIVITY.get(self._op_text)
        if activity is None:
            _LOGGER.debug("Unknown Sunray op %r — treating as paused", self._op_text)
            activity = LawnMowerActivity.PAUSED
        # Refine "Idle": if the charger is delivering voltage, the robot is docked
        if self._op_text == "Idle" and self._charging_voltage and self._charging_voltage > 1.0:
            activity = LawnMowerActivity.DOCKED
        return activity

    def _set_activity(self) -> None:
        """Recompute and push new activity to HA.

        LawnMowerEntity uses cached_property for `activity`, so we must
        invalidate that cache (by deleting the instance attribute if it exists)
        before calling async_write_ha_state so HA picks up the fresh value.
        """
        self._attr_activity = self._compute_activity()
        # Invalidate the cached_property so the base class re-reads _attr_activity
        self.__dict__.pop("activity", None)
        self.async_write_ha_state()

    # ── MQTT message handlers ────────────────────────────────────────────────

    @callback
    def _on_op(self, msg: mqtt.ReceiveMessage) -> None:
        self._op_text = msg.payload.strip()
        self._set_activity()

    @callback
    def _on_progress(self, msg: mqtt.ReceiveMessage) -> None:
        try:
            self._progress = int(msg.payload)
        except (ValueError, TypeError):
            self._progress = None
        self.async_write_ha_state()

    @callback
    def _on_bat_voltage(self, msg: mqtt.ReceiveMessage) -> None:
        try:
            self._battery_voltage = float(msg.payload)
        except (ValueError, TypeError):
            self._battery_voltage = None
        self.async_write_ha_state()

    @callback
    def _on_chg_voltage(self, msg: mqtt.ReceiveMessage) -> None:
        try:
            self._charging_voltage = float(msg.payload)
        except (ValueError, TypeError):
            self._charging_voltage = None
        # Changing charger voltage may flip Idle ↔ Docked
        self._set_activity()

    @callback
    def _on_chg_current(self, msg: mqtt.ReceiveMessage) -> None:
        try:
            self._charging_current = float(msg.payload)
        except (ValueError, TypeError):
            self._charging_current = None
        self.async_write_ha_state()

    # ── Service call handlers ────────────────────────────────────────────────

    async def async_start_mowing(self) -> None:
        """Start mowing."""
        await self._publish(CMD_START)

    async def async_pause(self) -> None:
        """Pause mowing (sends stop to robot)."""
        await self._publish(CMD_STOP)

    async def async_dock(self) -> None:
        """Return to dock."""
        await self._publish(CMD_DOCK)

    async def _publish(self, payload: str) -> None:
        topic = TOPIC_CMD.format(prefix=self._prefix)
        await mqtt.async_publish(self.hass, topic, payload)
        _LOGGER.debug("Published %r → %s", payload, topic)

    # ── Extra state attributes ───────────────────────────────────────────────

    @property
    def extra_state_attributes(self) -> dict:
        attrs: dict = {}
        if self._op_text is not None:
            attrs["op"] = self._op_text
        if self._progress is not None:
            attrs["progress"] = self._progress
        if self._battery_voltage is not None:
            attrs["battery_voltage"] = self._battery_voltage
        if self._charging_voltage is not None:
            attrs["charging_voltage"] = self._charging_voltage
        if self._charging_current is not None:
            attrs["charging_current"] = self._charging_current
        return attrs
