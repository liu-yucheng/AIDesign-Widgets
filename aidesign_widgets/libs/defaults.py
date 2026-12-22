"""Default values.

Not supposed to be changed.
Change only if you know what you are doing.
"""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import pathlib
from os import path as ospath

_join = ospath.join
_Path = pathlib.Path

_libs_path = str(_Path(__file__).parent)
_main_package_path = str(_Path(_libs_path).parent)
_repo_path = str(_Path(_main_package_path).parent)

default_configs_path = _join(_repo_path, "aidesign_widgets_default_configs")
"""Default configs path."""
default_app_data_path = _join(default_configs_path, "app_data")
"""Default command configs path."""

app_data_path = _join(_repo_path, "aidesign_widgets_app_data")
"""Command configs path."""
grid_crop_config_name = "grid_crop_config.json"
""""grid-crop" config name."""
rand_crop_config_name = "rand_crop_config.json"
""""rand-crop" config name."""
bulk_crop_config_name = "bulk_crop_config.json"
""""bulk-crop" config name."""
texture_dataset_config_name = "texture_dataset_config.json"
""""texture-dataset" config name."""

bulk_crop_backups_path = _join(app_data_path, "bulk_crop_backups")
""""bulk-crop" backup path."""
