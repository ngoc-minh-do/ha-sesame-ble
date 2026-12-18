# ha-sesame-ble

Home Assistant custom integration for Sesame smart locks via BLE. Fully local.

## Toolchain

- **Package manager**: `uv` — always use `uv sync`, `uv add`, `uv run` (not pip/poetry)
- **Python**: 3.14
- **Lint**: `uv run ruff check`
- **Format**: `uv run ruff format`
- **Typecheck**: `uv run pyright`
- **Full check**: `make check` (runs lint + format-check + typecheck)
- **Auto-fix**: `make fix` (ruff check --fix + ruff format)
- **Pre-commit**: Only ruff hooks (no pyright). Run `make install` to set up.
- **Dependencies**: Declared in `pyproject.toml` under `[dependency-groups] dev`

## Repo structure

| Path | Purpose |
|---|---|
| `custom_components/sesame_ble/` | **The only thing that matters** — HA integration dir |
| `sesame/` | Decompiled Android SDK sources (reference, gitignored) |
| `main.py` | Placeholder, no real code |

## Architecture

- `iot_class: local_push` — connects to lock on demand, receives BLE notifications
- Bluetooth service UUID: `0000fd81-0000-1000-8000-00805f9b34fb`
- Config flow: BLE scan → select device → enter base64 secret key (SK from QR code) → ECDH handshake
- Protocol: ECDH P-256 → AES-CCM (session encryption) + AES-CMAC (authentication)
- `SesameCoordinator` (DataUpdateCoordinator) manages connection lifecycle; `SesameDevice` handles BLE I/O
- Entities: lock (1) + battery sensor (1) per device

## Development

- **No tests exist** — verification is manual: copy `custom_components/sesame_ble/` into HA config's `custom_components/` and restart HA
- CI validates with HACS Action + hassfest on push/PR to `master`
- `NOTE.md` has user-local deployment commands (Proxmox-specific, not portable)
- Add your own `NOTE.md` (it's gitignored) for dev workflow notes

## Conventions

- Default branch: `master`
- Compatible HA version: `>=2024.1.0` (per `hacs.json`)
- Dependencies: `bleak` + `bleak-retry-connector` (declared in `manifest.json`)
- This repo uses `from __future__ import annotations` consistently
- Pyright-strict type checking in IDE; no `# type: ignore` without justification
