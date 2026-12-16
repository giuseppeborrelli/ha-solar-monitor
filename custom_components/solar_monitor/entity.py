"""Base entity: one Home Assistant device per display."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER
from .coordinator import SolarMonitorCoordinator


class SolarMonitorEntity(CoordinatorEntity[SolarMonitorCoordinator]):
    """Entity bound to a display; unique ids are <device_id>_<key>."""

    _attr_has_entity_name = True

    def __init__(self, coordinator: SolarMonitorCoordinator, key: str) -> None:
        super().__init__(coordinator)
        data = coordinator.data
        device_id = data["device_id"]
        self._attr_unique_id = f"{device_id}_{key}"
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, device_id)},
            name=data.get("name") or coordinator.config_entry.title,
            manufacturer=MANUFACTURER,
            model=data.get("model"),
            model_id=data.get("board"),
            sw_version=data.get("firmware"),
            serial_number=device_id,
            configuration_url=f"http://{coordinator.host}/",
        )
