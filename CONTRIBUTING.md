# Contributing

Thanks for your interest in contributing to Sesame BLE!

## Development Setup

```bash
git clone https://github.com/ngoc-minh-do/ha-sesame-ble.git
cd ha-sesame-ble
make install
```

This project uses [uv](https://docs.astral.sh/uv/) for dependency management. `make install` runs `uv sync` and installs the pre-commit hooks.

## Code Style

- Format with [Ruff](https://docs.astral.sh/ruff/)
- Type-check with [Pyright](https://github.com/microsoft/pyright)
- Run `make check` to run all checks (lint, format check, typecheck, tests)

## Commit Convention

Commits follow [Conventional Commits](https://www.conventionalcommits.org/) and are validated by [commitizen](https://commitizen-tools.github.io/commitizen/) in the `commit-msg` hook and in CI on pull requests, e.g. `fix(sesame_ble): handle reconnect`.

## Testing

Run the test suite without hardware:

```bash
uv run pytest
```

or run the full local gate with `make check`.

For manual integration verification, symlink or copy `custom_components/sesame_ble/` into your Home Assistant config's `custom_components/` directory, then restart Home Assistant.

## Pull Requests

1. Fork the repo and create a branch from `master`
2. Make your changes with conventional commits and ensure `make check` passes
3. Update `CHANGELOG.md` under `[Unreleased]` and docs if user-facing
4. Open a PR with a clear description and testing notes

Pull requests are squash-merged to keep history linear.

Report security vulnerabilities privately via [SECURITY.md](SECURITY.md) — do not open public issues. All participants must follow the [Code of Conduct](CODE_OF_CONDUCT.md).
