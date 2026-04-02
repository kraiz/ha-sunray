"""Device tracker entity for Ardumower Sunray — shows robot on the HA map."""
from __future__ import annotations

import logging

from homeassistant.components import mqtt
from homeassistant.components.device_tracker import TrackerEntity, SourceType
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DOMAIN,
    CONF_TOPIC_PREFIX,
    TOPIC_GPS_LAT,
    TOPIC_GPS_LON,
)

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up the Sunray GPS device tracker."""
    prefix = entry.data[CONF_TOPIC_PREFIX]
    async_add_entities([SunrayDeviceTracker(hass, entry, prefix)])


class SunrayDeviceTracker(TrackerEntity):
    """GPS position of the Sunray robot mower, shown on the HA map."""

    _attr_has_entity_name = True
    _attr_name = "GPS Position"
    _attr_source_type = SourceType.GPS

    def __init__(
        self,
        hass: HomeAssistant,
        entry: ConfigEntry,
        prefix: str,
    ) -> None:
        self.hass = hass
        self._entry = entry
        self._prefix = prefix
        self._attr_unique_id = f"{prefix}_device_tracker"
        self._lat: float | None = None
        self._lon: float | None = None

        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, prefix)},
            name=f"Sunray {prefix}",
            manufacturer="Ardumower",
            model="Sunray",
        )

    async def async_added_to_hass(self) -> None:
        async def sub(topic: str, handler) -> None:
            unsub = await mqtt.async_subscribe(self.hass, topic, handler)
            self._entry.async_on_unload(unsub)

        await sub(TOPIC_GPS_LAT.format(prefix=self._prefix), self._on_lat)
        await sub(TOPIC_GPS_LON.format(prefix=self._prefix), self._on_lon)

    @callback
    def _on_lat(self, msg: mqtt.ReceiveMessage) -> None:
        try:
            self._lat = float(msg.payload)
        except (ValueError, TypeError):
            self._lat = None
        self.async_write_ha_state()

    @callback
    def _on_lon(self, msg: mqtt.ReceiveMessage) -> None:
        try:
            self._lon = float(msg.payload)
        except (ValueError, TypeError):
            self._lon = None
        self.async_write_ha_state()

    @property
    def latitude(self) -> float | None:
        return self._lat

    @property
    def longitude(self) -> float | None:
        return self._lon
