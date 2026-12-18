# ha-sesame-ble

Home Assistant custom integration for Sesame smart locks via BLE. Fully local.

## Toolchain

- **Package manager**: `uv` — always use `uv sync`, `uv add`, `uv run` (not pip/poetry)
- **Python**: 3.14
- **Lint**: `uv run ruff check`
- **Format**: `uv run ruff format`
- **Typecheck**: `uv run pyright`
- **Tests**: `uv run pytest`
- **Full check**: `make check` (runs lint + format-check + typecheck + test)
- **Auto-fix**: `make fix` (ruff check --fix + ruff format)
- **Pre-commit**: ruff (check --fix + format), `uv-lock`, local pyright, and commitizen for commit messages. Run `make install` to set up; `make hooks-update` updates hook revisions.
- **Dependencies**: Declared in `pyproject.toml` under `[dependency-groups] dev`
- **Build**: `uv build` works via `uv_build` (`custom_components.sesame_ble` namespace layout); CI also runs it

## Repo structure

| Path | Purpose |
|---|---|
| `custom_components/sesame_ble/` | **The only thing that matters** — HA integration dir |
| `tests/` | Unit tests (pytest collects `unittest` cases; no lock/hardware required) |
| `sesame/` | Decompiled Android SDK sources (reference, gitignored) |

## Architecture

- `iot_class: local_push` — connects to the lock during setup and keeps the BLE link for push notifications
- Connection recovery: a disconnect or stale session marks entities unavailable and triggers automatic reconnect with backoff (5 s doubling to 300 s max), then re-syncs lock state and battery from the login response
- Periodic refresh option (default Off) sets the coordinator update interval; it reconnects only when disconnected or stale, so automatic reconnect is the primary recovery path
- Bluetooth service UUID: `0000fd81-0000-1000-8000-00805f9b34fb`
- Config flow: BLE scan → select device → enter base64 secret key (SK from QR code) → ECDH handshake
- Protocol: ECDH P-256 → AES-CCM (session encryption) + AES-CMAC (authentication)
- `SesameCoordinator` (DataUpdateCoordinator) manages connection lifecycle, reconnect task, and availability; `SesameDevice` handles BLE I/O, session staleness, and ignores disconnect callbacks from superseded clients
- Entities: lock (1) + battery sensor (1) per device; state is synced to `_attr_*` fields in `_handle_coordinator_update` (avoid overriding cached properties such as `is_locked`/`native_value` with `@property`)

## Development

- **Tests**: `tests/` runs with `make check` / `uv run pytest`; fake devices cover coordinator reconnect and session handling without hardware
- **Manual verification**: copy `custom_components/sesame_ble/` into HA config's `custom_components/` and restart HA
- CI: `CI` workflow runs lint, format check, pyright, pytest, and `uv build` on push/PR; HACS Action + hassfest on push/PR to `master`; manifest-version check on tags; `.github/dependabot.yml` updates `github-actions`, `uv`, and `pre-commit` weekly
- `NOTE.md` has user-local deployment commands (Proxmox-specific, not portable)
- Add your own `NOTE.md` (it's gitignored) for dev workflow notes

## Conventions

- Default branch: `master`
- Compatible HA version: `>=2024.1.0` (per `hacs.json`)
- Runtime dependencies: `bleak`, `bleak-retry-connector`, and `cryptography` are provided by Home Assistant; keep `manifest.json` `requirements` empty
- This repo uses `from __future__ import annotations` consistently
- Type checking: `pyright` runs via `make typecheck`; no broad `# type: ignore` — use targeted `# pyright: ignore[...]` only with justification (e.g. Home Assistant base-class `property`/`cached_property` conflicts)
