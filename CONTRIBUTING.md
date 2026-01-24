# Contributing to shap_interaction

Thanks for your interest in contributing! This document is a short entry point — see `docs/DEVELOPMENT.md` for full developer instructions.

## Code of Conduct
Please follow the `CODE_OF_CONDUCT.md` in this repository. By participating you agree to respect others.

## Quickstart (local)
1. Create a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

2. Install dev dependencies (choose one):

- If using pip:

```powershell
pip install -e .[dev]
# or if a requirements file exists
pip install -r requirements-dev.txt
```

If you use `uv` for development (recommended):

1. Install `uv` following the official docs: https://docs.astral.sh/uv/getting-started/installation/

	- On Windows you can use WinGet: `winget install --id=astral-sh.uv -e`
	- Or install via pipx for isolation: `pipx install uv`

2. Ensure the project Python version is available and pinned (example for Python 3.10):

```powershell
uv python install 3.10
uv python pin 3.10
```

3. Sync the project's dependencies into the environment:

```powershell
uv sync
```

4. Run commands in the project environment (examples):

```powershell
uv run python main.py
uv run pytest
```

3. Run tests:

```powershell
pytest
```

## Branches & Pull Requests
- Branch from `main` using a short, descriptive name: `feature/xxx` or `fix/yyy`.
- Open a Pull Request against `main` and include a clear description of the change.

PR checklist (please complete before requesting review):

- [ ] Tests added or updated
- [ ] Lint/format check passed
- [ ] Changelog entry added (if applicable)
- [ ] Relevant documentation updated

## Commit messages
We follow Conventional Commits (recommended): `type(scope): short description`.

Examples:

- `feat(parser): add support for foo`
- `fix(api): handle empty responses`

## Running linters and formatters
- Format with `black` and check with `ruff`/`flake8` (project may use one or more).
- We recommend setting up `pre-commit` hooks. See `docs/DEVELOPMENT.md` for examples.

## Where to find more
- Developer guide: `docs/DEVELOPMENT.md`
- Code of Conduct: `CODE_OF_CONDUCT.md`
- Issue & PR templates: `.github/` directory

If anything here is unclear, open an issue or a small PR to improve these docs.
