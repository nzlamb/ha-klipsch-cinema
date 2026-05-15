"""Base entity for Klipsch Cinema."""

from __future__ import annotations

from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.update_coordinator import CoordinatorEntity

from .const import DOMAIN, MANUFACTURER, MODEL
from .coordinator import KlipschCinemaCoordinator


class KlipschCinemaEntity(CoordinatorEntity[KlipschCinemaCoordinator]):
    _attr_has_entity_name = True

    def __init__(self, coordinator: KlipschCinemaCoordinator, entry_id: str) -> None:
        super().__init__(coordinator)
        self._entry_id = entry_id
        info = coordinator.device_info_data
        self._attr_device_info = DeviceInfo(
            identifiers={(DOMAIN, info.get("serial_number") or entry_id)},
            name=info.get("device_name") or "Klipsch Cinema",
            manufacturer=info.get("manufacturer") or MANUFACTURER,
            model=info.get("model_name") or MODEL,
            sw_version=info.get("sys_fw"),
            serial_number=info.get("serial_number"),
        )

    @property
    def _is_device_on(self) -> bool:
        data = self.coordinator.data
        return bool(
            data and data.get("power") is not False and data.get("volume") is not None
        )
