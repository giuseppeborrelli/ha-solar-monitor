"""Binary sensors from /status.json."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from homeassistant.components.binary_sensor import (
    BinarySensorDeviceClass,
    BinarySensorEntity,
    BinarySensorEntityDescription,
)
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback

from .coordinator import SolarMonitorConfigEntry, SolarMonitorCoordinator
from .entity import SolarMonitorEntity


@dataclass(frozen=True, kw_only=True)
class SolarMonitorBinaryDescription(BinarySensorEntityDescription):
    """Binary sensor description with the function that reads the value."""

    value_fn: Callable[[dict[str, Any]], bool | None]


BINARY_SENSORS: tuple[SolarMonitorBinaryDescription, ...] = (
    SolarMonitorBinaryDescription(
        key="portal",
        translation_key="portal",
        device_class=BinarySensorDeviceClass.CONNECTIVITY,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: bool(d.get("portal_enabled")) and bool(d.get("portal_registered")),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SolarMonitorConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(SolarMonitorBinarySensor(coordinator, desc) for desc in BINARY_SENSORS)


class SolarMonitorBinarySensor(SolarMonitorEntity, BinarySensorEntity):
    """A yes/no value read from /status.json."""

    entity_description: SolarMonitorBinaryDescription

    def __init__(
        self, coordinator: SolarMonitorCoordinator, description: SolarMonitorBinaryDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def is_on(self) -> bool | None:
        return self.entity_description.value_fn(self.coordinator.data)
