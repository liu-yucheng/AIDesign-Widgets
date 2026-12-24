# AIDesign-Pre-Modeling Documentation

AIDesign-Pre-Modeling is a Python application collection for image dataset preprocessing.

# Documents

- [User guide](user-guide.md) describes installation, commands, and configuration.
- [Architecture](architecture.md) describes the package layout, crop workflows, and utilities.
- [Development guide](development.md) describes the environment, tests, style, and release workflow.

# Quick Start

Run `uv sync` in the repository root to create `.venv` and install the application.

Run `uv run aid-pre help` to see the commands.

Run `uv run pytest` to run the test suite.

# Key Facts

- The package name is `aid_pre`.
- The command name is `aid-pre`.
- The Python requirement is 3.12 or newer.
- The application depends on Pillow.
- The project metadata is in `pyproject.toml`.
- The dependency lock is in `uv.lock`.
