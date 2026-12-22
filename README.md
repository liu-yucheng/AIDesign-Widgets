<!---
Copyright 2021-2026 Yucheng Liu. Under the AGPL 3.0 License.
AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .
-->

# AIDesign-Widgets

AIDesign widget collection application for image dataset preprocessing.

# Installation

This application uses `uv` and Python 3.12.

1. Go to the root directory of this repository.
2. If you use a graphical interface, open a command line window in this directory.
3. Run `uv sync`.
   This command creates `.venv`, installs the project in editable mode, and installs the dependencies from
   `pyproject.toml`.
4. Run `uv run widgets help` to check the command installation.

The project metadata and dependency pins are in `pyproject.toml` and `uv.lock`.

# Usage

Run the application from the repository root with `uv run widgets <command> ...`.

- `uv run widgets help` shows the command help page.
- `uv run widgets info` shows the package information.
- `uv run widgets grid-crop` crops an image with grid-aligned crop positions.
- `uv run widgets rand-crop` crops an image with randomly selected crop positions.
- `uv run widgets texture-dataset` builds a multi-scale, feature-enhanced, filtered, split, and augmented texture dataset.
- `uv run widgets path-name <relative-path>` prints a path name as a JSON-compatible quoted string.
- `uv run widgets bulk-crop grid` starts a bulk grid cropping session.
- `uv run widgets bulk-crop rand` starts a bulk random cropping session.

# Help Page

```text
Usage: widgets <command> ...
==== Commands ====
help:
    When:   You need help info. For example, now.
    How-to: widgets help
info:
    When:   You need package info.
    How-to: widgets info
grid-crop:
    When:   You want to crop a large image into small pieces, with the crop positions having a grid-like alignment.
    How-to: widgets grid-crop
rand-crop:
    When:   You want to crop a large image into small pieces, with randomly picked crop positions.
    How-to: widgets rand-crop
texture-dataset:
    When:   You want to build an enhanced, multi-scale, split, and augmented texture dataset.
    How-to: widgets texture-dataset
path-name:
    When:   You want to show a path name as an escaped string with quotes, which can be directly used in JSON.
    How-to: widgets path-name <relative-path>
bulk-crop:
    When:   You want to crop all the images in a folder and save the crops into subfolders of another folder.
    How-to: widgets bulk-crop <command> ...
    ==== Commands ====
    grid:
        When:   You want to start a bulk grid cropping session.
        How-to: widgets bulk-crop grid
    rand:
        When:   You want to start a bulk random cropping session.
        How-to: widgets bulk-crop rand
```

# Features

- Grid cropping with configurable crop resolution, crop grid size, start position, and resize resolution.
- Random cropping with configurable crop resolution, crop count, and resize resolution.
- Optional saved rotations and flips for each crop.
- Multi-scale texture dataset extraction with integer area reduction at configured scale factors.
- Per-channel contrast stretching, mean re-centering, and unsharp-mask feature enhancement.
- Fragment quality filtering, interest scoring, vein-rich stratified sampling, and spatially disjoint train, validation, and test blocks.
- Dihedral augmentation with all eight symmetry variants for training fragments.
- PNG dataset output with previews and a JSON manifest that records configuration, counts, and tool versions.
- Bulk cropping that applies the grid or random configuration to every image in a folder.
- Configuration files stored in the app data folder with automatic backups.

# Dependencies

See `pyproject.toml` and `uv.lock`.

# Testing

Run `uv run pytest` to execute the test suite.
Run `uv run python test_all.py` to execute the same tests with the unittest runner.

# Documentation

The project documentation is in the `docs/` directory.

- [Documentation index](docs/README.md)
- [User guide](docs/user-guide.md)
- [Architecture](docs/architecture.md)
- [Development guide](docs/development.md)

# Other `README` Files

Other `README.*` files in this repository are listed below.

- [Widgets application data `README`](aidesign_widgets_default_configs/app_data/README.md)

# Code Style

The source code follows the Google Python Style Guide and the repository style guides in `__styles__/`.

Use `uv run ruff format .` for formatting and imports.
Use `uv run ruff check .` for lint checks.
The maximum line length is 119 characters.

## Copyright

### Textual and Code Contents

```text
Copyright (C) 2021-2026 Yucheng Liu. Under the AGPL 3.0 License.
AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .
```

- [The AGPL 3.0 License.](./LICENSE)

### Non-textual or Non-code Contents

```text
Copyright (C) 2021-2026 Yucheng Liu. Under the CC-BY-SA 4.0 License.
CC-BY-SA 4.0 License: https://creativecommons.org/licenses/by-sa/4.0/legalcode.txt .
```

- [The CC-BY-SA 4.0 License.](./license-2)
