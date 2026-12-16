"""The Solar Monitor integration: local status of Solar Monitor displays."""

from __future__ import annotations

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant
from homeassistant.helpers import entity_registry as er

from .coordinator import SolarMonitorConfigEntry, SolarMonitorCoordinator

PLATFORMS: list[Platform] = [Platform.BINARY_SENSOR, Platform.SENSOR]

# Sensors that versions before 0.1.3 created disabled by default.
FORMERLY_DISABLED_KEYS = ("portal_last_contact", "ram_internal_min", "psram_free")


def _enable_formerly_disabled(hass: HomeAssistant, entry: SolarMonitorConfigEntry) -> None:
    """Enable the sensors older versions left disabled.

    Only entities disabled by the integration itself are touched: the ones
    a user turned off on purpose (disabled_by=user) stay off.
    """
    registry = er.async_get(hass)
    for reg_entry in er.async_entries_for_config_entry(registry, entry.entry_id):
        if reg_entry.disabled_by is not er.RegistryEntryDisabler.INTEGRATION:
            continue
        if reg_entry.unique_id.endswith(tuple(f"_{key}" for key in FORMERLY_DISABLED_KEYS)):
            registry.async_update_entity(reg_entry.entity_id, disabled_by=None)


async def async_setup_entry(hass: HomeAssistant, entry: SolarMonitorConfigEntry) -> bool:
    """Set up a display from a config entry."""
    _enable_formerly_disabled(hass, entry)
    coordinator = SolarMonitorCoordinator(hass, entry)
    await coordinator.async_config_entry_first_refresh()
    entry.runtime_data = coordinator
    await hass.config_entries.async_forward_entry_setups(entry, PLATFORMS)
    return True


async def async_unload_entry(hass: HomeAssistant, entry: SolarMonitorConfigEntry) -> bool:
    """Unload a config entry."""
    return await hass.config_entries.async_unload_platforms(entry, PLATFORMS)
