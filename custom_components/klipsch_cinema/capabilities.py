"""Model capability detection for Klipsch Cinema soundbars.

The Cinema 800 and Cinema 1200 share the same platform but differ in
hardware. This module is an attempt to handle any differences should an
opportunity arise to test a 1200.
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class KlipschCapabilities:
    """Feature flags and option lists for a specific model."""

    model_name: str
    has_surround: bool = False
    input_sources: dict = field(default_factory=dict)
    sound_modes: dict = field(default_factory=dict)
    has_atmos: bool = False


_INPUTS_800 = {
    "TV": "tv",
    "HDMI 1": "hdmi1",
    "HDMI 2": "hdmi2",
    "Digital": "spdif",
    "Analog": "aux",
    "Bluetooth": "bluetooth",
    "Google Cast": "googlecast",
    "Spotify": "spotify",
    "Alexa": "alexa",
    "AirPlay": "airplay",
}

# The 1200 is a 5.1.4 system with rear surrounds and height channels.
# Until confirmed via packet capture these are kept identical to the 800;
# only the hardware capability flags differ.
_INPUTS_1200 = {
    **_INPUTS_800,
    # "Input X": "inputx",
}

_SOUND_MODES_COMMON = {
    "Standard": "standard",
    "Direct": "direct",
    "Game": "game",
    "Movie": "movie",
    "Music": "music",
    "Party": "party",
}

CAPABILITIES_800 = KlipschCapabilities(
    model_name="Cinema 800",
    has_surround=False,  # Rear speakers are optional acessory for 800
    has_atmos=False,  # Height channels are simulated on 800
    input_sources=_INPUTS_800,
    sound_modes=_SOUND_MODES_COMMON,
)

CAPABILITIES_1200 = KlipschCapabilities(
    model_name="Cinema 1200",
    has_surround=True,
    has_atmos=True,
    input_sources=_INPUTS_1200,
    sound_modes=_SOUND_MODES_COMMON,
)

_MODEL_MAP: list[tuple[str, KlipschCapabilities]] = [
    ("1200", CAPABILITIES_1200),
    ("800", CAPABILITIES_800),
]


# REWRITE THIS TO USE MODEL_NAME FROM DEVICE
def detect_capabilities(device_info: dict) -> KlipschCapabilities:
    """Return capabilities for the detected model.
    The model is identified from reported model name. If we can't reiably
    determine it then assume model 800 as a safe lowest common deminator.
    has_surround is then overridden by whether the surround transmitter
    firmware version is populated — if surr_tx is empty/None the soundbar
    likely has no paired rear speakers
    """
    import dataclasses

    caps = CAPABILITIES_800
    model = (device_info.get("model_name") or "").strip()
    for substring, profile in _MODEL_MAP:
        if substring in model:
            caps = profile
            break

    # surr_tx version higher than 0 means optional rear speakers are connected
    has_surround = bool(
        device_info.get("surr_tx", "").strip().strip("0")
        if isinstance(device_info.get("surr_tx"), str)
        else device_info.get("surr_tx")
    )
    if has_surround != caps.has_surround:
        caps = dataclasses.replace(caps, has_surround=has_surround)

    return caps
