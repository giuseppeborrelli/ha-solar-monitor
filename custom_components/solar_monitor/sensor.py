"""Sensors from /status.json."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any

from homeassistant.components.sensor import (
    SensorDeviceClass,
    SensorEntity,
    SensorEntityDescription,
    SensorStateClass,
)
from homeassistant.const import (
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfInformation,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddConfigEntryEntitiesCallback
from homeassistant.util import dt as dt_util

from .coordinator import SolarMonitorConfigEntry, SolarMonitorCoordinator
from .entity import SolarMonitorEntity


def _boot_time(data: dict[str, Any]) -> datetime | None:
    """Last boot, rounded to the minute so the state does not change every poll."""
    uptime = data.get("uptime_s")
    if uptime is None:
        return None
    boot = dt_util.utcnow() - timedelta(seconds=int(uptime))
    return boot.replace(second=0, microsecond=0)


@dataclass(frozen=True, kw_only=True)
class SolarMonitorSensorDescription(SensorEntityDescription):
    """Sensor description with the function that reads the value."""

    value_fn: Callable[[dict[str, Any]], Any]


SENSORS: tuple[SolarMonitorSensorDescription, ...] = (
    SolarMonitorSensorDescription(
        key="rssi",
        translation_key="rssi",
        device_class=SensorDeviceClass.SIGNAL_STRENGTH,
        native_unit_of_measurement=SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("rssi_dbm"),
    ),
    SolarMonitorSensorDescription(
        key="last_boot",
        translation_key="last_boot",
        device_class=SensorDeviceClass.TIMESTAMP,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=_boot_time,
    ),
    SolarMonitorSensorDescription(
        key="reset_reason",
        translation_key="reset_reason",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("reset_reason"),
    ),
    SolarMonitorSensorDescription(
        key="firmware",
        translation_key="firmware",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("firmware"),
    ),
    SolarMonitorSensorDescription(
        key="ip",
        translation_key="ip",
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("ip"),
    ),
    SolarMonitorSensorDescription(
        key="local_page",
        translation_key="local_page",
        entity_category=EntityCategory.DIAGNOSTIC,
        # indirizzo della pagina locale della scheda: lo imposta il sensore
        # (serve l'host della configurazione), qui resta None
        value_fn=lambda d: None,
    ),
    SolarMonitorSensorDescription(
        key="portal_last_contact",
        translation_key="portal_last_contact",
        device_class=SensorDeviceClass.DURATION,
        native_unit_of_measurement=UnitOfTime.SECONDS,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=0,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("portal_last_contact_s"),
    ),
    SolarMonitorSensorDescription(
        key="ram_internal_free",
        translation_key="ram_internal_free",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.KIBIBYTES,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("ram_internal_free_kb"),
    ),
    SolarMonitorSensorDescription(
        key="ram_internal_min",
        translation_key="ram_internal_min",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.KIBIBYTES,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("ram_internal_min_kb"),
    ),
    SolarMonitorSensorDescription(
        key="psram_free",
        translation_key="psram_free",
        device_class=SensorDeviceClass.DATA_SIZE,
        native_unit_of_measurement=UnitOfInformation.KIBIBYTES,
        state_class=SensorStateClass.MEASUREMENT,
        entity_category=EntityCategory.DIAGNOSTIC,
        value_fn=lambda d: d.get("psram_free_kb"),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: SolarMonitorConfigEntry,
    async_add_entities: AddConfigEntryEntitiesCallback,
) -> None:
    coordinator = entry.runtime_data
    async_add_entities(SolarMonitorSensor(coordinator, desc) for desc in SENSORS)


class SolarMonitorSensor(SolarMonitorEntity, SensorEntity):
    """A value read from /status.json."""

    entity_description: SolarMonitorSensorDescription

    def __init__(
        self, coordinator: SolarMonitorCoordinator, description: SolarMonitorSensorDescription
    ) -> None:
        super().__init__(coordinator, description.key)
        self.entity_description = description

    @property
    def native_value(self) -> Any:
        if self.entity_description.key == "local_page":
            return self.coordinator.local_page_url
        return self.entity_description.value_fn(self.coordinator.data)
