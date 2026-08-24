DOMAIN = "klipsch_cinema"
DEFAULT_PORT = 80
DEFAULT_SCAN_INTERVAL = 30
MANUFACTURER = "Klipsch"
MODEL = "Cinema 800"

CONF_HOST = "host"
CONF_PORT = "port"
CONF_SCAN_INTERVAL = "scan_interval"

API_GET = "/api/getData"
API_SET = "/api/setData"

PATH_DEVICE_NAME = "settings:/deviceName"
PATH_MANUFACTURER = "settings:/system/manufacturer"
PATH_MODEL_NAME = "settings:/system/modelName"
PATH_MODEL_NUMBER = "settings:/system/modelNumber"
PATH_SERIAL_NUMBER = "settings:/system/serialNumber"
PATH_HW_REVISION = "settings:/cinema/hardwareRevision"
PATH_SW_VERSION = "settings:/version"
PATH_SW_REVISION = "cinema:/softwareRevision"
PATH_CAST_VERSION = "settings:/googlecast/castVersion"
PATH_HOST_FW = "hostlink:hostFirmwareVersion"
PATH_SYSTEM_ID = "cinema:/systemId"
PATH_HDMI_FW = "settings:/cinema/status/hdmiFwVersion"
PATH_DSP_FW = "settings:/cinema/dsp/fwVersion"
PATH_SUB_RX_FW = "settings:/cinema/status/subRxFwVersion"
PATH_SUB_TX_FW = "settings:/cinema/status/subTxFwVersion"
PATH_SURR_TX_FW = "settings:/cinema/status/surrTxFwVersion"
PATH_SURR_RX_FW = "settings:/cinema/status/surrRxFwVersion"

PATH_POWER = "powermanager:target"
PATH_POWER_SET = "powermanager:targetRequest"
PATH_MEDIA_CONTROL = "player:player/control"
PATH_VOLUME = "player:volume"
PATH_MUTE = "settings:/mediaPlayer/mute"
PATH_INPUT = "settings:/cinema/physicalAudioInput"
PATH_NIGHT_MODE = "settings:/cinema/nightMode"
PATH_DIALOG_MODE = "settings:/cinema/dialogMode"
PATH_POST_PROCESSOR = "settings:/cinema/postProcessorMode"
PATH_LED_MODE = "settings:/cinema/ledMode"
PATH_CHANNEL_VOLUME = "cinema:/channelVolumeSet"
PATH_BASS = "settings:/cinema/dsp/cinemaBass"
PATH_MID = "settings:/cinema/dsp/cinemaMid"
PATH_TREBLE = "settings:/cinema/dsp/cinemaTreble"
PATH_AUDIO_DECODER = "cinema:/audioDecoder"

INPUT_SOURCES = {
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
INPUT_SOURCES_REVERSE = {v: k for k, v in INPUT_SOURCES.items()}

NIGHT_MODES = {
    "Off": "nightMode_0",
    "1": "nightMode_1",
    "2": "nightMode_2",
}
NIGHT_MODES_REVERSE = {v: k for k, v in NIGHT_MODES.items()}

DIALOG_MODES = {
    "Off": "dialog_0",
    "1": "dialog_1",
    "2": "dialog_2",
    "3": "dialog_3",
}
DIALOG_MODES_REVERSE = {v: k for k, v in DIALOG_MODES.items()}

SOUND_MODES = {
    "Standard": "standard",
    "Direct": "direct",
    "Game": "game",
    "Movie": "movie",
    "Music": "music",
    "Party": "party",
}
SOUND_MODES_REVERSE = {v: k for k, v in SOUND_MODES.items()}

LED_MODES = {
    "Off": "off",
    "Low": "dim",
    "High": "normal",
}
LED_MODES_REVERSE = {v: k for k, v in LED_MODES.items()}

CHANNEL_SUB = "subwoofer"
CHANNEL_SURR_L = "surroundLeft"
CHANNEL_SURR_R = "surroundRight"
