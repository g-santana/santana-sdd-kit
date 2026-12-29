# Environments

How the stn-python skills find the environment of a component and run its tools. The project's manager decides: use the first row that matches the files of the component.

| The component has | Manager | Run a command | Create the environment | Check the lock | Add a package |
|---|---|---|---|---|---|
| `Pipfile` | pipenv | `pipenv run <command>` | `pipenv sync --dev` | `pipenv verify` | `pipenv install <package>`, with `--dev` for tests and tools |
| `uv.lock` | uv | `uv run <command>` | `uv sync --locked` | `uv lock --locked` | `uv add <package>`, with `--dev` for tests and tools |
| `poetry.lock` | Poetry | `poetry run <command>` | `poetry sync` | `poetry check --lock` | `poetry add <package>`, with `--group dev` for tests and tools |
| `requirements*.txt` | pip, in `.venv` | `.venv/bin/python -m <module>` | `python3 -m venv .venv`, then `.venv/bin/python -m pip install -r <file>` | none | add it, pinned, to the requirements file |

- Run every tool through the manager, from the component directory, so that it runs on the project's interpreter with the versions the lock pins: `pipenv run python -m pytest`, not a `pytest` from the machine. pipenv uses the `.venv` folder of the project when there is one.
- The Python version is the `python_version` under `[requires]` in the `Pipfile`, the `requires-python` of `pyproject.toml`, `.python-version`, or the base image of the `Dockerfile`. The environment's interpreter must match it: `<run> python --version`.
- When the environment does not exist, create it from the lock: that installs only what the project declares, at the versions it pins. Change the lock (`pipenv lock`, `pipenv update`, `uv lock --upgrade`, `poetry update`) only when the task changes a dependency, and commit it with the code.
- A tool the project does not declare is used only when it is already installed on the machine (`command -v ruff`). Never install a package, in the environment or on the machine, without the user's approval: report the check as not run, with the command that would add it, such as `pipenv install --dev ruff`.
- `pipenv audit` runs pip-audit from the environment. When pip-audit is missing, it offers to install it, and yes is the default answer: run it only after `pipenv run python -m pip_audit --version` succeeds.
