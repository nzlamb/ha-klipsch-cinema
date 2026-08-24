from __future__ import annotations

import asyncio
import logging
from typing import Any

import aiohttp

from .const import API_GET, API_SET, DEFAULT_PORT

_LOGGER = logging.getLogger(__name__)


class KlipschCinemaError(Exception):
    """General API error."""


class KlipschCinemaConnectionError(KlipschCinemaError):
    """Cannot reach the device."""


class KlipschCinemaAPI:
    """Async HTTP client for the Klipsch Cinema REST API."""

    def __init__(
        self,
        host: str,
        port: int = DEFAULT_PORT,
        session: aiohttp.ClientSession | None = None,
    ) -> None:
        self._host = host
        self._port = port
        self._session = session
        self._owns_session = session is None

    @property
    def base_url(self) -> str:
        return f"http://{self._host}:{self._port}"

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session

    async def close(self) -> None:
        if self._owns_session and self._session and not self._session.closed:
            await self._session.close()

    # ------------------------------------------------------------------
    # Low-level helpers
    # ------------------------------------------------------------------

    async def get_data(self, path: str) -> Any:
        """GET /api/getData?path=<path>&roles=value and return parsed JSON."""
        url = f"{self.base_url}{API_GET}"
        params = {"path": path, "roles": "value"}
        session = await self._get_session()
        try:
            async with session.get(
                url, params=params, timeout=aiohttp.ClientTimeout(total=10)
            ) as resp:
                resp.raise_for_status()
                return await resp.json(content_type=None)
        except aiohttp.ClientConnectorError as exc:
            raise KlipschCinemaConnectionError(
                f"Cannot connect to {self._host}: {exc}"
            ) from exc
        except aiohttp.ClientError as exc:
            raise KlipschCinemaError(f"API GET error for {path}: {exc}") from exc

    async def set_data(self, path: str, value: dict) -> Any:
        """POST /api/setData with roles=value."""
        return await self._post(path, "value", value)

    async def activate_data(self, path: str, value: dict) -> Any:
        """POST /api/setData with roles=activate (used for power, media controls)."""
        return await self._post(path, "activate", value)

    async def _post(self, path: str, roles: str, value: dict) -> Any:
        """Shared POST implementation for setData."""
        url = f"{self.base_url}{API_SET}"
        payload = {"path": path, "roles": roles, "value": value}
        session = await self._get_session()
        try:
            async with session.post(
                url,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=aiohttp.ClientTimeout(total=10),
            ) as resp:
                resp.raise_for_status()
                return await resp.json(content_type=None)
        except aiohttp.ClientConnectorError as exc:
            raise KlipschCinemaConnectionError(
                f"Cannot connect to {self._host}: {exc}"
            ) from exc
        except aiohttp.ClientError as exc:
            raise KlipschCinemaError(f"API POST error for {path}: {exc}") from exc

    # ------------------------------------------------------------------
    # Parsing helpers
    # ------------------------------------------------------------------

    def _normalise(self, data: Any) -> dict | None:
        """Return a single value dict regardless of API response shape.

        The soundbar is inconsistent across endpoints:
          - Most GETs return a bare JSON array:
              [{"type":"string_","string_":"Klipsch Cinema"}]
          - player:volume (and possibly others) return a wrapped object:
              {"path":"player:volume","roles":"value","value":{"type":"i32_","i32_":29}}
        """
        if isinstance(data, list) and data:
            return data[0]
        if isinstance(data, dict):
            if "value" in data and isinstance(data["value"], dict):
                return data["value"]
            if "type" in data:
                return data
        return None

    def _parse_string(self, data: Any) -> str | None:
        item = self._normalise(data)
        if item and item.get("type") == "string_":
            return item.get("string_")
        return None

    def _parse_int(self, data: Any) -> int | None:
        item = self._normalise(data)
        if item and item.get("type") == "i32_":
            return item.get("i32_")
        return None

    def _parse_bool(self, data: Any) -> bool | None:
        item = self._normalise(data)
        if item and item.get("type") == "bool_":
            return item.get("bool_")
        return None

    def _parse_double(self, data: Any) -> float | None:
        item = self._normalise(data)
        if item and item.get("type") == "double_":
            return item.get("double_")
        return None

    def _parse_typed(self, data: Any, type_key: str) -> str | None:
        """Parse a typed enum response e.g. {"type":"cinemaPostProcessorMode","cinemaPostProcessorMode":"direct"}."""
        item = self._normalise(data)
        if item:
            return item.get(type_key)
        return None

    # ------------------------------------------------------------------
    # Device info
    # ------------------------------------------------------------------

    async def get_device_name(self) -> str | None:
        from .const import PATH_DEVICE_NAME

        return self._parse_string(await self.get_data(PATH_DEVICE_NAME))

    async def get_manufacturer(self) -> str | None:
        from .const import PATH_MANUFACTURER

        return self._parse_string(await self.get_data(PATH_MANUFACTURER))

    async def get_model_name(self) -> str | None:
        from .const import PATH_MODEL_NAME

        return self._parse_string(await self.get_data(PATH_MODEL_NAME))

    async def get_model_number(self) -> str | None:
        from .const import PATH_MODEL_NUMBER

        return self._parse_string(await self.get_data(PATH_MODEL_NUMBER))

    async def get_model_name(self) -> str | None:
        from .const import PATH_MODEL_NAME

        return self._parse_string(await self.get_data(PATH_MODEL_NAME))

    async def get_serial_number(self) -> str | None:
        from .const import PATH_SERIAL_NUMBER

        return self._parse_string(await self.get_data(PATH_SERIAL_NUMBER))

    async def get_system_firmware(self) -> str | None:
        from .const import PATH_SW_VERSION

        return self._parse_string(await self.get_data(PATH_SW_VERSION))

    async def get_mcu_firmware(self) -> str | None:
        from .const import PATH_SW_REVISION

        return self._parse_string(await self.get_data(PATH_SW_REVISION))

    async def get_hdmi_firmware(self) -> str | None:
        from .const import PATH_HDMI_FW

        return self._parse_string(await self.get_data(PATH_HDMI_FW))

    async def get_dsp_firmware(self) -> str | None:
        from .const import PATH_DSP_FW

        return self._parse_string(await self.get_data(PATH_DSP_FW))

    async def get_sub_rx_version(self) -> str | None:
        from .const import PATH_SUB_RX_FW

        return self._parse_string(await self.get_data(PATH_SUB_RX_FW))

    async def get_sub_tx_version(self) -> str | None:
        from .const import PATH_SUB_TX_FW

        return self._parse_string(await self.get_data(PATH_SUB_TX_FW))

    async def get_surr_tx_version(self) -> str | None:
        from .const import PATH_SURR_TX_FW

        return self._parse_string(await self.get_data(PATH_SURR_TX_FW))

    async def get_surr_rx_version(self) -> str | None:
        from .const import PATH_SURR_RX_FW

        return self._parse_string(await self.get_data(PATH_SURR_RX_FW))

    async def get_cast_version(self) -> str | None:
        from .const import PATH_CAST_VERSION

        return self._parse_string(await self.get_data(PATH_CAST_VERSION))

    async def get_host_firmware(self) -> str | None:
        from .const import PATH_HOST_FW

        return self._parse_string(await self.get_data(PATH_HOST_FW))

    # ------------------------------------------------------------------
    # State queries
    # ------------------------------------------------------------------

    async def get_power(self) -> bool | None:
        """Return True if powered on.

        The device returns:
          [{"type":"powerTarget","powerTarget":{"target":"online","nextTarget":"none","nextReason":"none"}}]
        so we must drill into the nested powerTarget dict to find "target".
        """
        from .const import PATH_POWER

        data = await self.get_data(PATH_POWER)
        _LOGGER.debug("get_power raw response: %s", data)
        item = self._normalise(data)
        if item:
            if item.get("type") == "powerTarget":
                # Nested form: {"type":"powerTarget","powerTarget":{...,"target":"online",...}}
                nested = item.get("powerTarget") or {}
                val = nested.get("target", "")
            else:
                # Fallback: flat field names tried in priority order
                val = (
                    item.get("target")
                    or item.get("powermanagerTarget")
                    or item.get("string_")
                    or ""
                )
            _LOGGER.debug("get_power parsed target value: %r", val)
            return str(val).lower() == "online"
        return None

    async def get_volume(self) -> int | None:
        from .const import PATH_VOLUME

        data = await self.get_data(PATH_VOLUME)
        _LOGGER.debug("get_volume raw response: %s", data)
        result = self._parse_int(data)
        _LOGGER.debug("get_volume parsed: %s", result)
        return result

    async def get_mute(self) -> bool | None:
        from .const import PATH_MUTE

        return self._parse_bool(await self.get_data(PATH_MUTE))

    async def get_input(self) -> str | None:
        from .const import PATH_INPUT

        data = await self.get_data(PATH_INPUT)
        item = self._normalise(data)
        if item:
            return item.get("cinemaPhysicalAudioInput") or item.get("string_")
        return None

    async def get_night_mode(self) -> str | None:
        from .const import PATH_NIGHT_MODE

        data = await self.get_data(PATH_NIGHT_MODE)
        item = self._normalise(data)
        return item.get("cinemaNightMode") if item else None

    async def get_dialog_mode(self) -> str | None:
        from .const import PATH_DIALOG_MODE

        data = await self.get_data(PATH_DIALOG_MODE)
        item = self._normalise(data)
        return item.get("cinemaDialogMode") if item else None

    async def get_sound_mode(self) -> str | None:
        from .const import PATH_POST_PROCESSOR

        data = await self.get_data(PATH_POST_PROCESSOR)
        item = self._normalise(data)
        return item.get("cinemaPostProcessorMode") if item else None

    async def get_led_mode(self) -> str | None:
        from .const import PATH_LED_MODE

        data = await self.get_data(PATH_LED_MODE)
        item = self._normalise(data)
        return item.get("cinemaLEDMode") if item else None

    async def get_channel_volumes(self) -> dict | None:
        """Return the channel variant dict (keys: sub, surr_L, surr_R, etc.)."""
        from .const import PATH_CHANNEL_VOLUME

        data = await self.get_data(PATH_CHANNEL_VOLUME)
        item = self._normalise(data)
        if item and item.get("type") == "variant":
            return item.get("variant") or {}
        return item  # fallback

    async def get_bass(self) -> float | None:
        from .const import PATH_BASS

        return self._parse_double(await self.get_data(PATH_BASS))

    async def get_mid(self) -> float | None:
        from .const import PATH_MID

        return self._parse_double(await self.get_data(PATH_MID))

    async def get_treble(self) -> float | None:
        from .const import PATH_TREBLE

        return self._parse_double(await self.get_data(PATH_TREBLE))

    async def get_audio_decoder(self) -> str | None:
        from .const import PATH_AUDIO_DECODER

        data = await self.get_data(PATH_AUDIO_DECODER)
        item = self._normalise(data)
        return item.get("cinemaAudioDecoder") if item else None

    # ------------------------------------------------------------------
    # Control commands
    # ------------------------------------------------------------------

    async def set_power(self, on: bool) -> None:
        from .const import PATH_POWER_SET

        target = "online" if on else "networkStandby"
        await self.activate_data(PATH_POWER_SET, {"type": "target", "target": target})

    async def send_media_control(self, control: str) -> None:
        """Send a player control command: 'play', 'pause', 'next', 'previous'."""
        from .const import PATH_MEDIA_CONTROL

        await self.activate_data(
            PATH_MEDIA_CONTROL, {"type": "control", "control": control}
        )

    async def set_volume(self, volume: int) -> None:
        from .const import PATH_VOLUME

        await self.set_data(
            PATH_VOLUME, {"type": "i32_", "i32_": max(0, min(100, volume))}
        )

    async def set_mute(self, mute: bool) -> None:
        from .const import PATH_MUTE

        await self.set_data(PATH_MUTE, {"type": "bool_", "bool_": mute})

    async def set_input(self, source: str) -> None:
        """source is the API value e.g. 'tv', 'hdmi1'."""
        from .const import PATH_INPUT

        await self.set_data(
            PATH_INPUT,
            {"type": "cinemaPhysicalAudioInput", "cinemaPhysicalAudioInput": source},
        )

    async def set_night_mode(self, mode: str) -> None:
        """mode is API value e.g. 'nightMode_0'."""
        from .const import PATH_NIGHT_MODE

        await self.set_data(
            PATH_NIGHT_MODE, {"type": "cinemaNightMode", "cinemaNightMode": mode}
        )

    async def set_dialog_mode(self, mode: str) -> None:
        """mode is API value e.g. 'dialog_1'."""
        from .const import PATH_DIALOG_MODE

        await self.set_data(
            PATH_DIALOG_MODE, {"type": "cinemaDialogMode", "cinemaDialogMode": mode}
        )

    async def set_sound_mode(self, mode: str) -> None:
        """mode is API value e.g. 'movie'."""
        from .const import PATH_POST_PROCESSOR

        await self.set_data(
            PATH_POST_PROCESSOR,
            {"type": "cinemaPostProcessorMode", "cinemaPostProcessorMode": mode},
        )

    async def set_led_mode(self, mode: str) -> None:
        """mode is API value e.g. 'off', 'low', 'hi'."""
        from .const import PATH_LED_MODE

        await self.set_data(
            PATH_LED_MODE, {"type": "cinemaLEDMode", "cinemaLEDMode": mode}
        )

    async def set_channel_volume(self, channel: str, value: int) -> None:
        """Set a single channel volume (-6 to +6 dB).

        The device accepts a sparse variant with only the changed channel key,
        e.g. {"type":"variant","variant":{"sub":-4}}. No read-first needed.
        """
        from .const import PATH_CHANNEL_VOLUME

        clamped = max(-6, min(6, value))
        await self.set_data(
            PATH_CHANNEL_VOLUME, {"type": "variant", "variant": {channel: clamped}}
        )

    async def set_bass(self, value: float) -> None:
        from .const import PATH_BASS

        await self.set_data(
            PATH_BASS, {"type": "double_", "double_": float(max(-10, min(6, value)))}
        )

    async def set_mid(self, value: float) -> None:
        from .const import PATH_MID

        await self.set_data(
            PATH_MID, {"type": "double_", "double_": float(max(-10, min(6, value)))}
        )

    async def set_treble(self, value: float) -> None:
        from .const import PATH_TREBLE

        await self.set_data(
            PATH_TREBLE, {"type": "double_", "double_": float(max(-10, min(6, value)))}
        )

    # ------------------------------------------------------------------
    # Bulk state fetch (used by coordinator)
    # ------------------------------------------------------------------

    async def async_get_all_state(self) -> dict:
        """Fetch all dynamic state in parallel."""
        (
            power,
            volume,
            mute,
            input_src,
            night_mode,
            dialog_mode,
            sound_mode,
            led_mode,
            channel_vols,
            bass,
            mid,
            treble,
            audio_decoder,
        ) = await asyncio.gather(
            self.get_power(),
            self.get_volume(),
            self.get_mute(),
            self.get_input(),
            self.get_night_mode(),
            self.get_dialog_mode(),
            self.get_sound_mode(),
            self.get_led_mode(),
            self.get_channel_volumes(),
            self.get_bass(),
            self.get_mid(),
            self.get_treble(),
            self.get_audio_decoder(),
            return_exceptions=True,
        )

        def _safe(val):
            return None if isinstance(val, Exception) else val

        ch = _safe(channel_vols) or {}
        return {
            "power": _safe(power),
            "volume": _safe(volume),
            "mute": _safe(mute),
            "input": _safe(input_src),
            "night_mode": _safe(night_mode),
            "dialog_mode": _safe(dialog_mode),
            "sound_mode": _safe(sound_mode),
            "led_mode": _safe(led_mode),
            "sub_level": ch.get("sub"),
            "surr_left": ch.get("surr_L"),
            "surr_right": ch.get("surr_R"),
            "bass": _safe(bass),
            "mid": _safe(mid),
            "treble": _safe(treble),
            "audio_decoder": _safe(audio_decoder),
        }

    async def async_get_device_info(self) -> dict:
        """Fetch static device info in parallel."""
        (
            device_name,
            manufacturer,
            model_name,
            model_number,
            serial_number,
            sys_fw,
            mcu_fw,
            hdmi_fw,
            dsp_fw,
            sub_rx,
            sub_tx,
            surr_tx,
            surr_rx,
            cast_ver,
            host_fw,
        ) = await asyncio.gather(
            self.get_device_name(),
            self.get_manufacturer(),
            self.get_model_name(),
            self.get_model_number(),
            self.get_serial_number(),
            self.get_system_firmware(),
            self.get_mcu_firmware(),
            self.get_hdmi_firmware(),
            self.get_dsp_firmware(),
            self.get_sub_rx_version(),
            self.get_sub_tx_version(),
            self.get_surr_tx_version(),
            self.get_surr_rx_version(),
            self.get_cast_version(),
            self.get_host_firmware(),
            return_exceptions=True,
        )

        def _safe(val):
            return None if isinstance(val, Exception) else val

        return {
            "device_name": _safe(device_name),
            "manufacturer": _safe(manufacturer),
            "model_name": _safe(model_name),
            "model_number": _safe(model_number),
            "serial_number": _safe(serial_number),
            "sys_fw": _safe(sys_fw),
            "mcu_fw": _safe(mcu_fw),
            "hdmi_fw": _safe(hdmi_fw),
            "dsp_fw": _safe(dsp_fw),
            "sub_rx": _safe(sub_rx),
            "sub_tx": _safe(sub_tx),
            "surr_tx": _safe(surr_tx),
            "surr_rx": _safe(surr_rx),
            "cast_ver": _safe(cast_ver),
            "host_fw": _safe(host_fw),
        }
