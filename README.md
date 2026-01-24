# Shap time interactions

Short project README. See the contributing and developer guides for how to work on this project.

## Contributing
If you'd like to contribute, please read `CONTRIBUTING.md` and follow the `CODE_OF_CONDUCT.md`.

- Developer guide: `docs/DEVELOPMENT.md`
- Contributing rules: `CONTRIBUTING.md`
- Code of Conduct: `CODE_OF_CONDUCT.md`

When opening issues or pull requests, use the templates in `.github/` to make reviews faster.

## Development quickstart (uv)

This project uses `uv` for development. See https://docs.astral.sh/uv/ for installation and detailed docs.

Example (Windows PowerShell):

```powershell
# install uv (one-time), then install and pin Python and sync deps
pipx install uv
uv python install 3.10
uv python pin 3.10
uv sync

# run tests
uv run pytest
```

## Example notebook

An example notebook that demonstrates imports and kernel setup is available at `notebooks/forecasting_example.ipynb`.

To register a Jupyter kernel for this project (after `uv sync`):

```powershell
uv run python -m ipykernel install --user --name shap_interaction --display-name "shap_interaction"
```

To run the latest classic Jupyter Notebook (v7+) for the project:

```powershell
uv run jupyter notebook
```

Or start JupyterLab:

```powershell
uv run jupyter lab
```
