"""Base entity: one Home Assistant device per display."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, PRODUCT_PAGES, PUBLIC_SITE_URL
from .coordinator import SolarMonitorCoordinator


def product_page_url(board: str | None) -> str:
    """Pagina del modello sul sito pubblico, la home se il modello e' ignoto."""
    for marker, path in PRODUCT_PAGES:
        if board and marker in board:
            return PUBLIC_SITE_URL + path
    return PUBLIC_SITE_URL + "/"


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
            configuration_url=product_page_url(data.get("board")),
        )
