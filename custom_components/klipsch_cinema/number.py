from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Callable, Awaitable

from homeassistant.components.number import (
    NumberEntity,
    NumberEntityDescription,
    NumberMode,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.const import EntityCategory
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import KlipschCinemaCoordinator
from .entity_base import KlipschCinemaEntity
from .api import KlipschCinemaAPI

_LOGGER = logging.getLogger(__name__)


@dataclass
class KlipschNumberDescription(NumberEntityDescription):
    state_key: str = ""
    set_fn: Callable[[KlipschCinemaAPI, float], Awaitable[None]] | None = None
    requires: str | None = None


NUMBERS: tuple[KlipschNumberDescription, ...] = (
    KlipschNumberDescription(
        key="sub_level",
        name="Subwoofer Level",
        icon="mdi:speaker",
        native_min_value=-6,
        native_max_value=6,
        native_step=1,
        state_key="sub_level",
        set_fn=lambda api, v: api.set_channel_volume("sub", int(v)),
    ),
    KlipschNumberDescription(
        key="surr_left",
        name="Surround Left Level",
        icon="mdi:speaker",
        native_min_value=-6,
        native_max_value=6,
        native_step=1,
        state_key="surr_left",
        set_fn=lambda api, v: api.set_channel_volume("surr_L", int(v)),
        requires="has_surround",
    ),
    KlipschNumberDescription(
        key="surr_right",
        name="Surround Right Level",
        icon="mdi:speaker",
        native_min_value=-6,
        native_max_value=6,
        native_step=1,
        state_key="surr_right",
        set_fn=lambda api, v: api.set_channel_volume("surr_R", int(v)),
        requires="has_surround",
    ),
    KlipschNumberDescription(
        key="eq_bass",
        name="EQ Bass",
        icon="mdi:equalizer",
        native_min_value=-10,
        native_max_value=6,
        native_step=1,
        state_key="bass",
        set_fn=lambda api, v: api.set_bass(v),
    ),
    KlipschNumberDescription(
        key="eq_mid",
        name="EQ Mid",
        icon="mdi:equalizer",
        native_min_value=-10,
        native_max_value=6,
        native_step=1,
        state_key="mid",
        set_fn=lambda api, v: api.set_mid(v),
    ),
    KlipschNumberDescription(
        key="eq_treble",
        name="EQ Treble",
        icon="mdi:equalizer",
        native_min_value=-10,
        native_max_value=6,
        native_step=1,
        state_key="treble",
        set_fn=lambda api, v: api.set_treble(v),
    ),
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: KlipschCinemaCoordinator = hass.data[DOMAIN][entry.entry_id]
    caps = coordinator.capabilities
    entities = [
        KlipschNumber(coordinator, entry.entry_id, desc)
        for desc in NUMBERS
        if desc.requires is None or getattr(caps, desc.requires, False)
    ]
    async_add_entities(entities)


class KlipschNumber(KlipschCinemaEntity, NumberEntity):
    _attr_mode = NumberMode.SLIDER
    _attr_native_unit_of_measurement = "dB"
    _attr_entity_category = EntityCategory.CONFIG

    def __init__(
        self,
        coordinator: KlipschCinemaCoordinator,
        entry_id: str,
        description: KlipschNumberDescription,
    ) -> None:
        super().__init__(coordinator, entry_id)
        self.entity_description = description
        self._attr_unique_id = f"{entry_id}_{description.key}"
        self._attr_name = description.name
        self._attr_icon = description.icon
        self._attr_native_min_value = description.native_min_value
        self._attr_native_max_value = description.native_max_value
        self._attr_native_step = description.native_step
        self._description = description
        self._opt_value: float | None = None

    def _handle_coordinator_update(self) -> None:
        self._opt_value = None
        super()._handle_coordinator_update()

    @property
    def available(self) -> bool:
        return super().available and self._is_device_on

    @property
    def native_value(self) -> float | None:
        if self._opt_value is not None:
            return self._opt_value
        data = self.coordinator.data
        if data:
            val = data.get(self._description.state_key)
            if val is not None:
                return float(val)
        return None

    async def async_set_native_value(self, value: float) -> None:
        if not self._is_device_on:
            return
        self._opt_value = value
        self.async_write_ha_state()
        if self._description.set_fn:
            await self._description.set_fn(self.coordinator.api, value)
