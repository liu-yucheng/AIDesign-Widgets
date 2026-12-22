"""Texture dataset feature engineering, augmentation, and building package."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

from aidesign_widgets.libs.textures import builder, config, settings

TextureDatasetSettings = settings.TextureDatasetSettings
"""Validated texture dataset settings class."""

build_texture_dataset = builder.build_texture_dataset
"""Build a texture dataset from a raw configuration mapping."""

parse_texture_dataset_config = config.parse_texture_dataset_config
"""Validate and parse a texture dataset configuration mapping."""
