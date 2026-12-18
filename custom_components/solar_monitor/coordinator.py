"""Polling coordinator for a Solar Monitor display."""

from __future__ import annotations

import logging
from typing import Any

from homeassistant.config_entries import ConfigEntry
from homeassistant.const import CONF_HOST, CONF_PORT
from homeassistant.core import HomeAssistant
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import SolarMonitorError, async_fetch_status
from .const import DEFAULT_PORT, DOMAIN, SCAN_INTERVAL

_LOGGER = logging.getLogger(__name__)

type SolarMonitorConfigEntry = ConfigEntry[SolarMonitorCoordinator]


class SolarMonitorCoordinator(DataUpdateCoordinator[dict[str, Any]]):
    """Reads /status.json every SCAN_INTERVAL."""

    config_entry: SolarMonitorConfigEntry

    def __init__(self, hass: HomeAssistant, entry: SolarMonitorConfigEntry) -> None:
        super().__init__(
            hass,
            _LOGGER,
            config_entry=entry,
            name=DOMAIN,
            update_interval=SCAN_INTERVAL,
        )
        self._session = async_get_clientsession(hass)

    @property
    def host(self) -> str:
        return self.config_entry.data[CONF_HOST]

    @property
    def port(self) -> int:
        return self.config_entry.data.get(CONF_PORT, DEFAULT_PORT)

    @property
    def local_page_url(self) -> str:
        """Pagina informativa della scheda in rete locale."""
        if self.port == DEFAULT_PORT:
            return f"http://{self.host}/"
        return f"http://{self.host}:{self.port}/"

    async def _async_update_data(self) -> dict[str, Any]:
        try:
            return await async_fetch_status(self._session, self.host, self.port)
        except SolarMonitorError as err:
            raise UpdateFailed(str(err)) from err
