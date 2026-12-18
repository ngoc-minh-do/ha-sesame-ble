.PHONY: install lint format format-check typecheck test audit check fix clean precommit hooks-update release

install:
	uv sync
	uv run pre-commit install --hook-type pre-commit --hook-type commit-msg

lint:
	uv run ruff check

format:
	uv run ruff format

typecheck:
	uv run pyright

audit:
	uv audit --locked

check: lint format-check typecheck test

format-check:
	uv run ruff format --check

test:
	uv run pytest; EXIT_CODE=$$?; if [ $$EXIT_CODE -eq 5 ]; then exit 0; else exit $$EXIT_CODE; fi

fix:
	uv run ruff check --fix
	uv run ruff format

precommit:
	uv run pre-commit run --all-files

hooks-update:
	uv run pre-commit autoupdate

release:
	uv run cz bump $(if $(VERSION),$(VERSION),) --no-verify
	git push --follow-tags

clean:
	find . -type d -name __pycache__ -exec rm -rf {} +
	rm -rf .ruff_cache .pyright_cache .pytest_cache
