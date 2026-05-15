# Klipsch Cinema — Home Assistant Custom Integration

A custom Home Assistant component for operating Klipsch Cinema series sound bars via an undocumented local REST API.

It communicates entirely over the local network no with cloud dependency or Klipsch account required. It was developed from a combination of sniffing traffic of the official Klipsch Connect app and reverse engineering the sound bar firmware.

This isn't the most responsive component out there as all communications are performed using explicit HTTP calls. There doesn't appear to be any support for web sockets or other asynchronous communication. Some commands take the sound bar a second or so to apply which doesn't help the situation!

## Disclaimer
**This component is not produced, supported or endorsed by Klipsch.** It provides useful functionality for the author and is made available as-is, where-is without any support or implied warranty. The author is not responsible for any use, misuse or damage as a result of using this software.

Klipsch is a registered trademark of Premium Audio Company, LLC.

## Device Support
This component has been tested on a Cinema 800 sound bar. The Cinema 1200 is also based on the same platform so should also work, however I don't have access to one so the additional features it has won't be available. Other models and product ranges are not supported.

The Cinema 800 has optional surround speakers which are supported by this component. The Klipsch Connect app does not appears to have a means of detecting this as it prompts the user to determine whether these are installed. This component attempts to determine whether the surround speakers are connected by reading the value of the surround transmitter firmware version.

## Features

### Controls
| Entity | Type | Description |
|---|---|---|
| Media Player | `media_player` | Power, volume (0–100), mute, input source, sound mode |
| Night Mode | `select` | Off / 1 / 2 |
| Dialog Enhancement | `select` | Off / 1 / 2 / 3 |
| Display Brightness | `select` | Off / Low / High |
| EQ Bass | `number` | −10 to +6 dB |
| EQ Mid | `number` | −10 to +6 dB |
| EQ Treble | `number` | −10 to +6 dB |
| Subwoofer Level | `number` | −6 to +6 dB |
| Surround Left Level | `number` | −6 to +6 dB |
| Surround Right Level | `number` | −6 to +6 dB |

Surround controls are only visible if the component detects that the optional surround speakers are installed.

### Input Sources
TV, HDMI 1,  HDMI 2, Digital, Analog, Bluetooth, Google Cast, Spotify, Alexa, AirPlay

Note that network-based sources cannot be manually selected in Home Assistant as they rely on an external application initiating the connection. This is a limitation of the sound bar itself.

### Sound Modes
Standard, Direct, Game, Movie, Music, Party

Refer to the original instruction manual for a description of how each mode affects the sound output. I recommend Direct for normal use and Party if you need it really loud.

## Installation

### HACS (recommended)
1. Add this repository as a **custom repository** in HACS (category: Integration).
2. Install **Klipsch Cinema**.
3. Restart Home Assistant.

### Manual
1. Copy the `custom_components/klipsch_cinema` directory into your
   `<config>/custom_components/` directory.
2. Restart Home Assistant.

## Configuration
1. Go to **Settings → Devices & Services → Add Integration**.
2. Search for **Klipsch Cinema**.
3. Enter:
   - **IP Address** — the local IP of your soundbar (e.g. `192.168.1.50`)
   - **Port** — default `80`
   - **Scan Interval** — how often to poll in seconds (default `30`)

The integration will auto-discover the device name and serial number and create a single HA device.

## API Notes
The sound bar exposes an undocumented and unauthenticated REST API:

- **GET** `http://<ip>/api/getData?path=<path>&roles=value`
  Returns a JSON array, e.g. `[{"type":"i32_","i32_":55}]`
- **POST** `http://<ip>/api/setData`
  JSON array body: `{"path":"...","roles":"value","value":{...}}`

## Limitations and Known Issues
- The controls can be quite laggy depending on how often the component is configured to poll the device. This is partly due to the sound bar itself taking a moment to process some commands (e.g. sound mode).
- Automatic discovery is not implemented so you will need to provide the sound bar's IP address.
- Controls cannot be modified when the sound bar is in standby. Sending any set commands to the sound bar while it is in standby will power it on so this has been deliberately disabled in the component.

## Troubleshooting
| Symptom | Fix |
|---|---|
| "Cannot connect" during setup | Confirm the soundbar is powered on and the IP is correct. Try `curl http://<ip>/api/getData?path=settings:/deviceName&roles=value` from the HA host. |
| Entities show as unavailable | The sound bar may be in standby. Turn it on or reduce the polling interval so HA recovers quickly once it comes back. |
| Control values incorrect | Try waiting a moment for the next poll cycle or decreasing the polling interval. |

## License
This software is licensed under the GNU General Public License (GPL) v3.0
