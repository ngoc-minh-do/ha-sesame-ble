# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Unit tests for coordinator reconnect/resync and device session handling
- CI workflow (lint, format, typecheck, tests, build), pre-commit hooks, and Dependabot config
- `uv_build` packaging metadata and Open Source project files (security, conduct, PR template)

### Changed

- Updated documentation for reconnect behavior and tests
- Aligned Ruff, Pyright, pytest, and pre-commit configuration

### Fixed

- Automatic BLE reconnect and state re-sync after disconnect or stale session
- Pyright type errors across config flow, crypto, device, and entities

## [0.1.3] - 2026-12-16

### Fix

- **sesame_ble**: fail clearly when no Bluetooth scanner sees the lock

## [0.1.2] - 2026-08-02

### Feat

- add Makefile targets for test, precommit, and release
- add commitizen for conventional commits

### Fix

- remove bleak deps from manifest.json requirements

## [0.1.1] - 2026-07-26

### Fix

- align with Android SDK protocol

### Refactor

- modernlize code way

## [0.1.0] - 2026-07-15

### Added

- initial integration using Home Assistant Bluetooth wrappers
- QR code pairing to extract public and secret keys
- BLE communication with Sesame smart locks
- DataUpdateCoordinator + CoordinatorEntity pattern
- lock binary sensor with correct state mapping
- session staleness detection and reconnection logic
- command queuing and chunked BLE transmission
- RSSI-based device sorting
- GitHub issue templates, CONTRIBUTING, LICENSE

[Unreleased]: https://github.com/ngoc-minh-do/ha-sesame-ble/compare/v0.1.3...HEAD
[0.1.3]: https://github.com/ngoc-minh-do/ha-sesame-ble/releases/tag/v0.1.3
[0.1.2]: https://github.com/ngoc-minh-do/ha-sesame-ble/releases/tag/v0.1.2
[0.1.1]: https://github.com/ngoc-minh-do/ha-sesame-ble/releases/tag/v0.1.1
[0.1.0]: https://github.com/ngoc-minh-do/ha-sesame-ble/releases/tag/v0.1.0
