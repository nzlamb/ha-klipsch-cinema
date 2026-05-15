"""DataUpdateCoordinator for Klipsch Cinema."""

from __future__ import annotations

import logging
from datetime import timedelta

from homeassistant.core import HomeAssistant
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator, UpdateFailed

from .api import KlipschCinemaAPI, KlipschCinemaError
from .capabilities import KlipschCapabilities, detect_capabilities, CAPABILITIES_800
from .const import DEFAULT_SCAN_INTERVAL, DOMAIN

_LOGGER = logging.getLogger(__name__)


class KlipschCinemaCoordinator(DataUpdateCoordinator):
    """Polls the Klipsch Cinema soundbar for state updates."""

    def __init__(
        self,
        hass: HomeAssistant,
        api: KlipschCinemaAPI,
        scan_interval: int = DEFAULT_SCAN_INTERVAL,
    ) -> None:
        super().__init__(
            hass,
            _LOGGER,
            name=DOMAIN,
            update_interval=timedelta(seconds=scan_interval),
        )
        self.api = api
        self.device_info_data: dict = {}
        # Populated after async_fetch_device_info(); safe default until then.
        self.capabilities: KlipschCapabilities = CAPABILITIES_800

    async def async_fetch_device_info(self) -> None:
        """One-time fetch of static device info, then detect model capabilities."""
        try:
            self.device_info_data = await self.api.async_get_device_info()
        except KlipschCinemaError as exc:
            _LOGGER.warning("Could not fetch device info: %s", exc)
            self.device_info_data = {}

        self.capabilities = detect_capabilities(self.device_info_data)
        _LOGGER.info(
            "Detected Klipsch model: %s — surround=%s (surr_tx=%r), atmos=%s",
            self.capabilities.model_name,
            self.capabilities.has_surround,
            self.device_info_data.get("surr_tx"),
            self.capabilities.has_atmos,
        )

    async def _async_update_data(self) -> dict:
        try:
            return await self.api.async_get_all_state()
        except KlipschCinemaError as exc:
            raise UpdateFailed(
                f"Error communicating with Klipsch Cinema soundbar: {exc}"
            ) from exc
