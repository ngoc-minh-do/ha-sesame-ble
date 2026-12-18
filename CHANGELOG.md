# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [v0.1.5] - 2026-12-18

### Changed

- **deps-dev**: bump commitizen from 4.17.0 to 4.20.1
- **deps**: bump the uv group across 1 directory with 3 updates
- **deps-dev**: bump pre-commit from 4.6.0 to 4.7.0
- **deps-dev**: bump ruff from 0.15.21 to 0.17.7
- **deps-dev**: bump pyright from 1.1.411 to 1.1.414
- **deps**: bump ruff-pre-commit from v0.15.21 to 0.17.7

### Fixed

- restore changelog format and release tooling


## [v0.1.4] - 2026-12-18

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

## [v0.1.3] - 2026-12-16

### Fixed

- **sesame_ble**: fail clearly when no Bluetooth scanner sees the lock

## [v0.1.2] - 2026-08-02

### Added

- add Makefile targets for test, precommit, and release
- add commitizen for conventional commits

### Fixed

- remove bleak deps from manifest.json requirements

## [v0.1.1] - 2026-07-26

### Changed

- modernlize code way

### Fixed

- align with Android SDK protocol

## [v0.1.0] - 2026-07-15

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
- HACS configuration and brand images
- pre-commit hooks for ruff linting and formatting
- Makefile with install/lint/format/typecheck/fix/clean targets
- CI workflows for GitHub Actions

### Changed

- migrated from persistent connection to on-demand connect pattern
- refactored entities to use DataUpdateCoordinator + CoordinatorEntity
- improved status parsing and logging
- timed connection timeout values
- renamed integration to "Sesame BLE"
- sorted manifest keys
- modernlized code patterns
- aligned protocol with Android SDK reference

### Fixed

- InvalidTag exception handling during BLE notifications
- session staleness when decrypt fails with InvalidTag
- wrong lock binary sensor state
- config flow translation
- BleTransmitter.getChunk() bug when fragments > 0
- rssi not coming from device
