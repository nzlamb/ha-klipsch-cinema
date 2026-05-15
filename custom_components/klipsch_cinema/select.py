from __future__ import annotations

import logging

from homeassistant.components.select import SelectEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import (
    DIALOG_MODES,
    DIALOG_MODES_REVERSE,
    DOMAIN,
    LED_MODES,
    LED_MODES_REVERSE,
    NIGHT_MODES,
    NIGHT_MODES_REVERSE,
)
from .coordinator import KlipschCinemaCoordinator
from .entity_base import KlipschCinemaEntity

_LOGGER = logging.getLogger(__name__)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: KlipschCinemaCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities(
        [
            KlipschNightModeSelect(coordinator, entry.entry_id),
            KlipschDialogModeSelect(coordinator, entry.entry_id),
            KlipschLEDModeSelect(coordinator, entry.entry_id),
        ]
    )


class _KlipschSelectBase(KlipschCinemaEntity, SelectEntity):
    _attr_entity_category = EntityCategory.CONFIG
    _data_key: str = ""
    _modes: dict = {}
    _modes_reverse: dict = {}

    def __init__(self, coordinator: KlipschCinemaCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id)
        self._opt_option: str | None = None

    def _handle_coordinator_update(self) -> None:
        self._opt_option = None
        super()._handle_coordinator_update()

    @property
    def available(self) -> bool:
        return super().available and self._is_device_on

    @property
    def current_option(self) -> str | None:
        if self._opt_option is not None:
            return self._opt_option
        data = self.coordinator.data
        if data and data.get(self._data_key):
            return self._modes_reverse.get(data[self._data_key])
        return None

    async def async_select_option(self, option: str) -> None:
        self._opt_option = option
        self.async_write_ha_state()
        await self._async_send(option)

    async def _async_send(self, option: str) -> None:
        raise NotImplementedError


class KlipschNightModeSelect(_KlipschSelectBase):
    _attr_name = "Night Mode"
    _attr_icon = "mdi:weather-night"
    _data_key = "night_mode"
    _modes = NIGHT_MODES
    _modes_reverse = NIGHT_MODES_REVERSE

    def __init__(self, coordinator: KlipschCinemaCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id)
        self._attr_unique_id = f"{entry_id}_night_mode"
        self._attr_options = list(NIGHT_MODES.keys())

    async def _async_send(self, option: str) -> None:
        await self.coordinator.api.set_night_mode(NIGHT_MODES[option])


class KlipschDialogModeSelect(_KlipschSelectBase):
    _attr_name = "Dialog Enhancement"
    _attr_icon = "mdi:account-voice"
    _data_key = "dialog_mode"
    _modes = DIALOG_MODES
    _modes_reverse = DIALOG_MODES_REVERSE

    def __init__(self, coordinator: KlipschCinemaCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id)
        self._attr_unique_id = f"{entry_id}_dialog_mode"
        self._attr_options = list(DIALOG_MODES.keys())

    async def _async_send(self, option: str) -> None:
        await self.coordinator.api.set_dialog_mode(DIALOG_MODES[option])


class KlipschLEDModeSelect(_KlipschSelectBase):
    _attr_name = "Display Brightness"
    _attr_icon = "mdi:brightness-6"
    _data_key = "led_mode"
    _modes = LED_MODES
    _modes_reverse = LED_MODES_REVERSE

    def __init__(self, coordinator: KlipschCinemaCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id)
        self._attr_unique_id = f"{entry_id}_led_mode"
        self._attr_options = list(LED_MODES.keys())

    async def _async_send(self, option: str) -> None:
        await self.coordinator.api.set_led_mode(LED_MODES[option])
