# Sesame BLE

Home Assistant custom integration for [CANDY HOUSE](https://jp.candyhouse.co/) Sesame smart locks via Bluetooth Low Energy. Fully local — no hub or cloud account required.

[![CI](https://github.com/ngoc-minh-do/ha-sesame-ble/actions/workflows/ci.yml/badge.svg)](https://github.com/ngoc-minh-do/ha-sesame-ble/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Version](https://img.shields.io/github/v/tag/ngoc-minh-do/ha-sesame-ble)](https://github.com/ngoc-minh-do/ha-sesame-ble/tags)

## Features

- Fully local BLE control — no hub or cloud account
- Lock/unlock with lock state (`locked`, `unlocked`, `locking`, `unlocking`)
- Battery level sensor
- Automatic reconnect and state re-sync after a BLE disconnect or stale session
- Optional background refresh interval
- Config flow pairing from the Sesame app QR code SK value

## Supported Devices

- Sesame 4 (JP)

## Requirements

- Home Assistant with the [Bluetooth](https://www.home-assistant.io/integrations/bluetooth/) integration enabled
- A working BLE adapter (built-in or USB dongle) or an ESPHome Bluetooth proxy in range of the lock

## Installation

### HACS (Recommended)

[![Open your Home Assistant instance and open the HACS repository.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=ngoc-minh-do&repository=ha-sesame-ble&category=integration)

Or manually in HACS:

1. Open HACS → **Integrations** → **⋮** (menu) → **Custom repositories**
2. Paste `https://github.com/ngoc-minh-do/ha-sesame-ble` and select **Integration**
3. Search for **Sesame BLE** and install
4. Restart Home Assistant

### Manual

```bash
git clone https://github.com/ngoc-minh-do/ha-sesame-ble.git
cp -r ha-sesame-ble/custom_components/sesame_ble /path/to/your/ha-config/custom_components/
```

Or download the source and copy the `custom_components/sesame_ble/` folder into your Home Assistant configuration's `custom_components/` directory.

Restart Home Assistant after copying the files.

## Setup

1. Go to **Settings** → **Devices & Services** → **Add Integration** → search for **Sesame BLE**
2. Home Assistant will scan for nearby Sesame devices. Select your lock from the list.
3. Enter the **Secret Key (SK)** from your Sesame device:
   - Open the official Sesame app
   - Go to your device's settings → **Share Key** → **QR Code**
   - Scan the QR code and extract the full content (it's a base64 string starting with `SSM`)
   - Paste it into the Home Assistant config flow

The integration will attempt a secure ECDH handshake and register your device.

## Entities

| Entity | Description |
|---|---|
| `lock.sesame_4_lock` | Lock control — supports `lock`, `unlock`, `is_locked`, `is_locking`, `is_unlocking` |
| `sensor.sesame_4_battery` | Battery level in percent |

## Configuration

Once added, you can configure the integration via **Options** (gear icon on the integration card):

| Option | Default | Description |
|---|---|---|
| Refresh interval | Off | How often the coordinator refreshes its state, reconnecting if the link is down or the session is stale. Options: Off, 5min, 10min, 30min, 60min |

Status changes are pushed over BLE while connected. If the connection drops or the encrypted session goes stale, the lock and battery entities become unavailable, the integration reconnects automatically with backoff (5 s up to 5 min), and state is re-synced from the login response.

## Known Limitations

- Sesame 4 (JP) is the only currently supported/tested model.
- The lock accepts a single BLE central connection at a time; another app or central connecting can drop Home Assistant's link. The integration reconnects automatically when the link becomes available.
- Requires a Home Assistant Bluetooth adapter or ESPHome Bluetooth proxy in range.
- The refresh interval is a connection/state refresh fallback, not continuous lock polling.

## How It Works

The integration establishes a BLE connection during setup and keeps it open to receive status notifications. If the link drops (for example, another Bluetooth central connects or the lock goes out of range), it reconnects automatically with exponential backoff and re-syncs the lock state and battery level. The protocol uses:

- **ECDH** (P-256 curve) for session key exchange
- **AES-CCM** for encrypted BLE communication
- **AES-CMAC** for message authentication

All communication is fully authenticated and encrypted using your device's secret key.

## Development

Requires [uv](https://docs.astral.sh/uv/) and Python 3.14.

```bash
make install       # uv sync + install pre-commit hooks
make check         # ruff lint/format, pyright, pytest
make precommit     # run all pre-commit hooks
make hooks-update  # update pre-commit hook revisions
uv build           # build sdist + wheel
```

Tests run without lock hardware; see [CONTRIBUTING.md](CONTRIBUTING.md) for the manual verification workflow.

## Contributing

Contributions are welcome — see [CONTRIBUTING.md](CONTRIBUTING.md). By participating, you agree to follow the [Code of Conduct](CODE_OF_CONDUCT.md). Report security issues privately as described in [SECURITY.md](SECURITY.md), never as public issues.

## License

[MIT](LICENSE) © ngoc-minh-do
