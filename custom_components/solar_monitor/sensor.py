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
    PERCENTAGE,
    SIGNAL_STRENGTH_DECIBELS_MILLIWATT,
    EntityCategory,
    UnitOfElectricCurrent,
    UnitOfElectricPotential,
    UnitOfEnergy,
    UnitOfInformation,
    UnitOfPower,
    UnitOfTime,
)
from homeassistant.core import HomeAssistant, callback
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


# Plant data (firmware 2026.12.22.1 or later). A sensor is created the first
# time its value arrives, so older firmware and plants without a battery do not
# get entities that stay unknown forever.
PLANT_SENSORS: tuple[SolarMonitorSensorDescription, ...] = (
    SolarMonitorSensorDescription(
        key="pv_power",
        translation_key="pv_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("pv_power_w"),
    ),
    SolarMonitorSensorDescription(
        key="load_power",
        translation_key="load_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("load_power_w"),
    ),
    SolarMonitorSensorDescription(
        key="grid_export",
        translation_key="grid_export",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("grid_export_w"),
    ),
    SolarMonitorSensorDescription(
        key="battery_soc",
        translation_key="battery_soc",
        device_class=SensorDeviceClass.BATTERY,
        native_unit_of_measurement=PERCENTAGE,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("battery_soc_pct"),
    ),
    # Boat data (4" display, firmware 2026.12.27.1 or later). pv_power and
    # battery_soc above are shared: on the boat they are the solar panel and the
    # service battery.
    SolarMonitorSensorDescription(
        key="panel_voltage",
        translation_key="panel_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=lambda d: d.get("panel_voltage_v"),
    ),
    SolarMonitorSensorDescription(
        key="solar_current",
        translation_key="solar_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d.get("solar_current_a"),
    ),
    SolarMonitorSensorDescription(
        key="solar_yield_today",
        translation_key="solar_yield_today",
        device_class=SensorDeviceClass.ENERGY,
        native_unit_of_measurement=UnitOfEnergy.KILO_WATT_HOUR,
        state_class=SensorStateClass.TOTAL_INCREASING,
        suggested_display_precision=2,
        value_fn=lambda d: d.get("solar_yield_today_kwh"),
    ),
    SolarMonitorSensorDescription(
        key="battery_voltage",
        translation_key="battery_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=lambda d: d.get("battery_voltage_v"),
    ),
    SolarMonitorSensorDescription(
        key="battery_current",
        translation_key="battery_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d.get("battery_current_a"),
    ),
    SolarMonitorSensorDescription(
        key="starter_voltage",
        translation_key="starter_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=lambda d: d.get("starter_voltage_v"),
    ),
    SolarMonitorSensorDescription(
        key="charger_power",
        translation_key="charger_power",
        device_class=SensorDeviceClass.POWER,
        native_unit_of_measurement=UnitOfPower.WATT,
        state_class=SensorStateClass.MEASUREMENT,
        value_fn=lambda d: d.get("charger_power_w"),
    ),
    SolarMonitorSensorDescription(
        key="charger_voltage",
        translation_key="charger_voltage",
        device_class=SensorDeviceClass.VOLTAGE,
        native_unit_of_measurement=UnitOfElectricPotential.VOLT,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=2,
        value_fn=lambda d: d.get("charger_voltage_v"),
    ),
    SolarMonitorSensorDescription(
        key="charger_current",
        translation_key="charger_current",
        device_class=SensorDeviceClass.CURRENT,
        native_unit_of_measurement=UnitOfElectricCurrent.AMPERE,
        state_class=SensorStateClass.MEASUREMENT,
        suggested_display_precision=1,
        value_fn=lambda d: d.get("charger_current_a"),
    ),
)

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

    added: set[str] = set()

    @callback
    def _add_plant_sensors() -> None:
        new = [
            desc
            for desc in PLANT_SENSORS
            if desc.key not in added and desc.value_fn(coordinator.data) is not None
        ]
        if new:
            added.update(desc.key for desc in new)
            async_add_entities(SolarMonitorSensor(coordinator, desc) for desc in new)

    _add_plant_sensors()
    entry.async_on_unload(coordinator.async_add_listener(_add_plant_sensors))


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
