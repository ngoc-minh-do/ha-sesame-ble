# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).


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

## v0.1.4 (2026-12-18)

### Fix

- **sesame_ble**: resolve pyright type errors
- **sesame_ble**: auto-reconnect and re-sync state after BLE drop

## v0.1.3 (2026-12-16)

### Fix

- **sesame_ble**: fail clearly when no Bluetooth scanner sees the lock

## v0.1.2 (2026-08-02)

### Feat

- add Makefile targets for test, precommit, and release
- add commitizen for conventional commits

### Fix

- remove bleak deps from manifest.json requirements

## v0.1.1 (2026-07-26)

### Fix

- **sesame_ble**: align with Android SDK protocol

## v0.1.0 (2026-07-15)

### Refactor

- migrate to DataUpdateCoordinator + CoordinatorEntity
