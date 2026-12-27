"""Config flow: zeroconf discovery (_solarmonitor._tcp) or manual host."""

from __future__ import annotations

import logging
from typing import Any

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow, ConfigFlowResult
from homeassistant.const import CONF_HOST, CONF_NAME, CONF_PORT
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.service_info.zeroconf import ZeroconfServiceInfo

from .api import SolarMonitorError, async_fetch_status
from .const import DEFAULT_PORT, DOMAIN

_LOGGER = logging.getLogger(__name__)


class SolarMonitorConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle a config flow for Solar Monitor."""

    VERSION = 1

    def __init__(self) -> None:
        self._host: str | None = None
        self._port: int = DEFAULT_PORT
        self._name: str | None = None

    async def _async_probe(self, host: str, port: int) -> dict[str, Any]:
        return await async_fetch_status(async_get_clientsession(self.hass), host, port)

    async def async_step_zeroconf(
        self, discovery_info: ZeroconfServiceInfo
    ) -> ConfigFlowResult:
        """A display announced itself on the network."""
        port = discovery_info.port or DEFAULT_PORT
        device_id = discovery_info.properties.get("id")
        if not device_id:
            return self.async_abort(reason="not_solar_monitor")

        await self.async_set_unique_id(device_id)

        # Prefer the mDNS host name (solar-monitor-7.local): the router may hand
        # the display a new IP after a Wi-Fi reconnect, and Home Assistant
        # resolves .local names itself. Fall back to the IP if the name does
        # not answer.
        status: dict[str, Any] | None = None
        host = discovery_info.host
        hostname = (discovery_info.hostname or "").rstrip(".")
        if hostname.endswith(".local"):
            try:
                status = await self._async_probe(hostname, port)
            except SolarMonitorError:
                _LOGGER.debug("%s does not answer, using %s", hostname, host)
            else:
                host = hostname

        # already configured: store the (possibly new) address and reload
        self._abort_if_unique_id_configured(updates={CONF_HOST: host, CONF_PORT: port})

        if status is None:
            try:
                status = await self._async_probe(host, port)
            except SolarMonitorError:
                return self.async_abort(reason="cannot_connect")

        self._host = host
        self._port = port
        self._name = status.get("name") or discovery_info.name.split(".")[0]
        self.context["title_placeholders"] = {"name": self._name}
        return await self.async_step_zeroconf_confirm()

    async def async_step_zeroconf_confirm(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Ask the user to confirm the discovered display."""
        if user_input is not None:
            return self.async_create_entry(
                title=self._name or "Solar Monitor",
                data={CONF_HOST: self._host, CONF_PORT: self._port, CONF_NAME: self._name},
            )
        self._set_confirm_only()
        return self.async_show_form(
            step_id="zeroconf_confirm",
            description_placeholders={"name": self._name, "host": self._host},
        )

    async def async_step_user(
        self, user_input: dict[str, Any] | None = None
    ) -> ConfigFlowResult:
        """Manual setup by host name or IP."""
        errors: dict[str, str] = {}
        if user_input is not None:
            host = user_input[CONF_HOST].strip()
            port = user_input.get(CONF_PORT, DEFAULT_PORT)
            try:
                status = await self._async_probe(host, port)
            except SolarMonitorError:
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(status["device_id"])
                self._abort_if_unique_id_configured(updates={CONF_HOST: host, CONF_PORT: port})
                name = status.get("name") or host
                return self.async_create_entry(
                    title=name, data={CONF_HOST: host, CONF_PORT: port, CONF_NAME: name}
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_HOST, default="solar-monitor-10.local"): str,
                vol.Optional(CONF_PORT, default=DEFAULT_PORT): int,
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
