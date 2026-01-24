# Development Guide

This document expands the short instructions in `CONTRIBUTING.md` and explains how to set up and work on the project locally.

## Who should read this
Developers who want to run, test, and contribute code.

-## Prerequisites
- - Python 3.8+ (or the version declared in `pyproject.toml`).
- - Git
- Optional: `uv` if you use it for dependency and environment management (https://docs.astral.sh/uv/).

## Local setup
1. Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

2. Install dependencies

- Using uv (recommended for this project):

Follow the uv docs for installation: https://docs.astral.sh/uv/getting-started/installation/

Example (Windows PowerShell):

```powershell
# install uv (one-time, recommended via pipx or winget)
# pipx install uv
# or
# winget install --id=astral-sh.uv -e

# add project runtime and project dependencies (this will modify pyproject.toml)
uv add pandas scikit-learn lightgbm jupyter ipykernel shapiq skforecast

# add development tools
uv add --dev pytest black pre-commit ruff

# sync the environment to the lockfile
uv sync

# run commands in the project environment
uv run python main.py
uv run pytest
```

- If you prefer a pip-based workflow, install from `requirements-dev.txt`:

```powershell
pip install -r requirements-dev.txt
```

If this repo uses a `requirements-dev.txt`, use `pip install -r requirements-dev.txt`.

## Project layout (high level)
- `main.py` — project entry point
- `devguide/` — short local developer notes
- `docs/` — longer documentation (this file)

Adjust module paths and commands for your local layout.

## Running and debugging
 - Run the main app:

```powershell
python main.py
```

- Run a single test file:

```powershell
pytest tests/test_module.py -q
```

## Tests and CI
- Unit tests: `pytest`
- Coverage: `pytest --cov`
- CI should run tests and linters on each PR; see the repository CI config (e.g., `.github/workflows/`).

## Linters and pre-commit
- Common tools: `black`, `ruff`/`flake8`, `isort`.
- Optionally install `pre-commit` and enable hooks:

```powershell
pip install pre-commit
pre-commit install
pre-commit run --all-files
```

## Jupyter kernel setup
After syncing `uv` for the project, register an IPython kernel so Jupyter can use the project environment:

```powershell
# from your normal shell (will use the uv-run environment)
uv run python -m ipykernel install --user --name shap_interaction --display-name "shap_interaction"

# then start the latest Jupyter Notebook (classic) or JupyterLab and select the "shap_interaction" kernel
# To run the classic Notebook (v7+):
uv run jupyter notebook

# Or start JupyterLab:
uv run jupyter lab
```

## Release process
- Update `CHANGELOG.md` with a short entry for the change.
- Bump the version (use semantic versioning).
- Create a release tag and publish according to your release workflow.

## Troubleshooting
- If tests fail locally but pass in CI, check environment differences (Python version, installed extras).
- If dependency problems occur, recreate the environment and reinstall dependencies.

## Notes
Keep this guide focused on commands and examples that are fast to run. If something here needs more detail, improve this file with a PR.
