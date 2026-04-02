"""Config flow for Ardumower Sunray MQTT integration."""
from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.components.mqtt import async_wait_for_mqtt_client

from .const import DOMAIN, CONF_TOPIC_PREFIX, DEFAULT_TOPIC_PREFIX

STEP_USER_SCHEMA = vol.Schema(
    {
        vol.Required(CONF_TOPIC_PREFIX, default=DEFAULT_TOPIC_PREFIX): str,
    }
)


class SunrayMqttConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Sunray MQTT."""

    VERSION = 1

    async def async_step_user(
        self, user_input: dict | None = None
    ) -> ConfigFlowResult:
        errors: dict[str, str] = {}

        if user_input is not None:
            prefix = user_input[CONF_TOPIC_PREFIX].strip().strip("/")

            # Prevent duplicate entries for the same robot prefix
            await self.async_set_unique_id(prefix)
            self._abort_if_unique_id_configured()

            # Make sure the MQTT integration is ready
            if not await async_wait_for_mqtt_client(self.hass):
                errors["base"] = "mqtt_not_ready"
            else:
                return self.async_create_entry(
                    title=f"Sunray ({prefix})",
                    data={CONF_TOPIC_PREFIX: prefix},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=STEP_USER_SCHEMA,
            errors=errors,
        )
