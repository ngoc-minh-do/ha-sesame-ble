# Contributing

Thanks for your interest in contributing to Sesame BLE!

## Development Setup

```bash
git clone https://github.com/ngoc-minh-do/ha-sesame-ble.git
cd ha-sesame-ble
uv sync
```

This project uses [uv](https://docs.astral.sh/uv/) for dependency management.

## Code Style

- Format with [Ruff](https://docs.astral.sh/ruff/)
- Type-check with [Pyright](https://github.com/microsoft/pyright)
- Run `make check` to run all checks (lint, format check, typecheck, tests)

## Testing

Run the test suite without hardware:

```bash
uv run pytest
```

For manual integration verification, symlink or copy `custom_components/sesame_ble/` into your Home Assistant config's `custom_components/` directory, then restart Home Assistant.

## Pull Requests

1. Fork the repo and create a branch from `master`
2. Make your changes and ensure `make check` passes
3. Open a PR with a clear description of the change
