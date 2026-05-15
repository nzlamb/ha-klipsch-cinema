from __future__ import annotations

import logging
from dataclasses import dataclass

from homeassistant.components.sensor import SensorEntity, SensorEntityDescription
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import KlipschCinemaCoordinator
from .entity_base import KlipschCinemaEntity

_LOGGER = logging.getLogger(__name__)


@dataclass
class KlipschSensorDescription(SensorEntityDescription):
    info_key: str = ""


SENSORS: tuple[KlipschSensorDescription, ...] = (
    KlipschSensorDescription(
        key="device_name",
        name="Device Name",
        icon="mdi:speaker",
        info_key="device_name",
    ),
    KlipschSensorDescription(
        key="model_name", name="Model Name", icon="mdi:speaker", info_key="model_name"
    ),
    KlipschSensorDescription(
        key="model_number",
        name="Model Number",
        icon="mdi:information-outline",
        info_key="model_number",
    ),
    KlipschSensorDescription(
        key="serial_number",
        name="Serial Number",
        icon="mdi:barcode",
        info_key="serial_number",
    ),
    KlipschSensorDescription(
        key="sys_fw", name="System Firmware", icon="mdi:chip", info_key="sys_fw"
    ),
    KlipschSensorDescription(
        key="mcu_fw", name="MCU Firmware", icon="mdi:chip", info_key="mcu_fw"
    ),
    KlipschSensorDescription(
        key="hdmi_fw", name="HDMI Firmware", icon="mdi:hdmi-port", info_key="hdmi_fw"
    ),
    KlipschSensorDescription(
        key="dsp_fw", name="DSP Firmware", icon="mdi:chip", info_key="dsp_fw"
    ),
    KlipschSensorDescription(
        key="sub_rx", name="Sub Rx Version", icon="mdi:subwoofer", info_key="sub_rx"
    ),
    KlipschSensorDescription(
        key="sub_tx", name="Sub Tx Version", icon="mdi:subwoofer", info_key="sub_tx"
    ),
    KlipschSensorDescription(
        key="surr_tx",
        name="Surround Tx Version",
        icon="mdi:speaker-wireless",
        info_key="surr_tx",
    ),
    KlipschSensorDescription(
        key="surr_rx",
        name="Surround Rx Version",
        icon="mdi:speaker-wireless",
        info_key="surr_rx",
    ),
    KlipschSensorDescription(
        key="cast_ver", name="Google Cast Version", icon="mdi:cast", info_key="cast_ver"
    ),
    KlipschSensorDescription(
        key="host_fw", name="Host Firmware Version", icon="mdi:chip", info_key="host_fw"
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: KlipschCinemaCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        KlipschInfoSensor(coordinator, entry.entry_id, desc) for desc in SENSORS
    )


class KlipschInfoSensor(KlipschCinemaEntity, SensorEntity):
    _attr_entity_category = EntityCategory.DIAGNOSTIC

    def __init__(
        self,
        coordinator: KlipschCinemaCoordinator,
        entry_id: str,
        description: KlipschSensorDescription,
    ) -> None:
        super().__init__(coordinator, entry_id)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"
        self._attr_name = description.name
        self._attr_icon = description.icon
        self._info_key = description.info_key

    async def async_added_to_hass(self) -> None:
        """Do not subscribe to coordinator updates — value is static."""

    @property
    def should_poll(self) -> bool:
        return False

    @property
    def native_value(self) -> str | None:
        return self.coordinator.device_info_data.get(self._info_key)
