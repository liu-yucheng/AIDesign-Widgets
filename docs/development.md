# AIDesign-Widgets Development Guide

# Environment

AIDesign-Widgets uses `uv` with Python 3.12.

The project metadata is in `pyproject.toml`.
The resolved dependency versions are in `uv.lock`.
The Python version file is `.python-version`.

# Dependency Management

Use `uv lock` after a dependency change.
Use `uv sync` to update `.venv`.
Use `uv run <command>` to run a command in the project environment.

Do not add a `requirements.txt` file.

# Testing

Run the full test suite with `uv run pytest`.

The test suite in `aidesign_widgets/tests/test_as_blackbox.py` tests the command executables as a black box.
It tests the help, info, path name, grid crop, random crop, texture dataset, and bulk crop commands.
The unit tests in `aidesign_widgets/tests/test_image_features.py` test the feature engineering and
augmentation primitives.

The tests use the default test images and configurations in `aidesign_widgets_default_configs/test_data/`.
The test run creates and removes temporary folders in the repository root.

# Code Style

The code follows the Google Python Style Guide and the style guides in `__styles__/`.

Run `uv run ruff format .` to format the code and organize the imports.
Run `uv run ruff check .` to check the code.
The maximum line length is 119 characters.

Keep one complete sentence on each line in a docstring and in Markdown source files.
End each docstring paragraph and Markdown paragraph with a blank line.

# Release Workflow

Use `gbu` for the release workflow.

The repository uses the `main`, `rel`, and `dev` branches.
Create a feature commit with `gbu update-feature <branch-name> <message>`.
Merge the development updates with `gbu merge-dev-updates`.
Tag the main branch with `gbu tag-main v<major>.<minor>.<patch>`.
Push the branches and tags with `gbu push-updates`.

The current major version is 2.1.0.

Do not commit `.venv`, app data, or test data.
