from __future__ import annotations

import logging

from homeassistant.components.media_player import (
    MediaPlayerEntity,
    MediaPlayerEntityFeature,
    MediaPlayerState,
)
from homeassistant.config_entries import ConfigEntry
from homeassistant.core import HomeAssistant
from homeassistant.helpers.entity_platform import AddEntitiesCallback

from .const import DOMAIN
from .coordinator import KlipschCinemaCoordinator
from .entity_base import KlipschCinemaEntity

_LOGGER = logging.getLogger(__name__)

SUPPORTED_FEATURES = (
    MediaPlayerEntityFeature.TURN_ON
    | MediaPlayerEntityFeature.TURN_OFF
    | MediaPlayerEntityFeature.VOLUME_SET
    | MediaPlayerEntityFeature.VOLUME_MUTE
    | MediaPlayerEntityFeature.SELECT_SOURCE
    | MediaPlayerEntityFeature.SELECT_SOUND_MODE
    | MediaPlayerEntityFeature.PLAY
    | MediaPlayerEntityFeature.PAUSE
    | MediaPlayerEntityFeature.NEXT_TRACK
    | MediaPlayerEntityFeature.PREVIOUS_TRACK
)


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    coordinator: KlipschCinemaCoordinator = hass.data[DOMAIN][entry.entry_id]
    async_add_entities([KlipschCinemaMediaPlayer(coordinator, entry.entry_id)])


class KlipschCinemaMediaPlayer(KlipschCinemaEntity, MediaPlayerEntity):
    """Main media player entity for Klipsch Cinema soundbar."""

    _attr_name = None  # Use device name as entity name
    _attr_supported_features = SUPPORTED_FEATURES

    def __init__(self, coordinator: KlipschCinemaCoordinator, entry_id: str) -> None:
        super().__init__(coordinator, entry_id)
        self._attr_unique_id = f"{entry_id}_media_player"
        caps = coordinator.capabilities
        self._attr_source_list = list(caps.input_sources.keys())
        self._attr_sound_mode_list = list(caps.sound_modes.keys())
        # Optimistic state cache — updated immediately on command, cleared on poll
        self._opt_volume: float | None = None
        self._opt_mute: bool | None = None
        self._opt_source: str | None = None
        self._opt_sound_mode: str | None = None

    def _clear_optimistic(self) -> None:
        self._opt_volume = None
        self._opt_mute = None
        self._opt_source = None
        self._opt_sound_mode = None

    def _handle_coordinator_update(self) -> None:
        """Clear optimistic cache when fresh data arrives."""
        self._clear_optimistic()
        super()._handle_coordinator_update()

    @property
    def state(self) -> MediaPlayerState | None:
        data = self.coordinator.data
        if data is None:
            return None
        power = data.get("power")
        if power is False:
            return MediaPlayerState.OFF
        if power is True or data.get("volume") is not None:
            return MediaPlayerState.ON
        return MediaPlayerState.OFF

    @property
    def volume_level(self) -> float | None:
        if self._opt_volume is not None:
            return self._opt_volume
        data = self.coordinator.data
        if data and data.get("volume") is not None:
            return data["volume"] / 100.0
        return None

    @property
    def is_volume_muted(self) -> bool | None:
        if self._opt_mute is not None:
            return self._opt_mute
        data = self.coordinator.data
        return data.get("mute") if data else None

    @property
    def source(self) -> str | None:
        if self._opt_source is not None:
            return self._opt_source
        data = self.coordinator.data
        if data and data.get("input"):
            sources_rev = {
                v: k for k, v in self.coordinator.capabilities.input_sources.items()
            }
            return sources_rev.get(data["input"], data["input"])
        return None

    @property
    def sound_mode(self) -> str | None:
        if self._opt_sound_mode is not None:
            return self._opt_sound_mode
        data = self.coordinator.data
        if data and data.get("sound_mode"):
            modes_rev = {
                v: k for k, v in self.coordinator.capabilities.sound_modes.items()
            }
            return modes_rev.get(data["sound_mode"], data["sound_mode"])
        return None

    @property
    def extra_state_attributes(self) -> dict:
        data = self.coordinator.data
        return {"audio_codec": (data or {}).get("audio_decoder")}

    # Power — always available regardless of state
    async def async_turn_on(self) -> None:
        await self.coordinator.api.set_power(True)
        await self.coordinator.async_request_refresh()

    async def async_turn_off(self) -> None:
        await self.coordinator.api.set_power(False)
        await self.coordinator.async_request_refresh()

    # Controls — only sent when on; optimistic UI update before poll
    async def async_set_volume_level(self, volume: float) -> None:
        if not self._is_device_on:
            return
        self._opt_volume = volume
        self.async_write_ha_state()
        await self.coordinator.api.set_volume(int(volume * 100))

    async def async_mute_volume(self, mute: bool) -> None:
        if not self._is_device_on:
            return
        self._opt_mute = mute
        self.async_write_ha_state()
        await self.coordinator.api.set_mute(mute)

    async def async_select_source(self, source: str) -> None:
        if not self._is_device_on:
            return
        self._opt_source = source
        self.async_write_ha_state()
        api_value = self.coordinator.capabilities.input_sources.get(
            source, source.lower()
        )
        await self.coordinator.api.set_input(api_value)

    async def async_select_sound_mode(self, sound_mode: str) -> None:
        if not self._is_device_on:
            return
        self._opt_sound_mode = sound_mode
        self.async_write_ha_state()
        api_value = self.coordinator.capabilities.sound_modes.get(
            sound_mode, sound_mode.lower()
        )
        await self.coordinator.api.set_sound_mode(api_value)

    async def async_media_play(self) -> None:
        if not self._is_device_on:
            return
        await self.coordinator.api.send_media_control("play")

    async def async_media_pause(self) -> None:
        if not self._is_device_on:
            return
        await self.coordinator.api.send_media_control("pause")

    async def async_media_play_pause(self) -> None:
        if not self._is_device_on:
            return
        await self.coordinator.api.send_media_control("pause")

    async def async_media_next_track(self) -> None:
        if not self._is_device_on:
            return
        await self.coordinator.api.send_media_control("next")

    async def async_media_previous_track(self) -> None:
        if not self._is_device_on:
            return
        await self.coordinator.api.send_media_control("previous")
