"""Texture dataset configuration parsing and validation."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import typing

from aidesign_widgets.libs.textures import config_defaults as defaults
from aidesign_widgets.libs.textures import config_sections
from aidesign_widgets.libs.textures import settings as texture_settings


def _parse_input_paths(raw_config: typing.Mapping[str, typing.Any]) -> tuple[tuple[str, ...], typing.Union[str, None]]:
    """Parse explicit input paths and the optional input folder.

    Args:
        raw_config (typing.Mapping[str, typing.Any]): Raw configuration mapping.

    Returns:
        tuple[tuple[str, ...], typing.Union[str, None]]: Input path tuple and input folder.

    Raises:
        ValueError: If no input source is configured or the paths value is invalid.
    """
    input_paths_value = raw_config.get("input_paths", [])
    if input_paths_value is None:
        input_paths_value = []
    if not isinstance(input_paths_value, (list, tuple)):
        raise ValueError("input_paths must be a list of file or folder paths")
    input_paths = tuple(str(path) for path in input_paths_value)
    input_folder_value = raw_config.get("input_folder")
    input_folder = None if input_folder_value is None else str(input_folder_value)
    if not input_paths and (input_folder is None or len(input_folder) == 0):
        raise ValueError("input_paths or input_folder must specify at least one source image or folder")
    return input_paths, input_folder


def parse_texture_dataset_config(
    raw_config: typing.Mapping[str, typing.Any],
) -> texture_settings.TextureDatasetSettings:
    """Validate and parse a texture dataset configuration mapping.

    Args:
        raw_config (typing.Mapping[str, typing.Any]): Raw configuration mapping.

    Returns:
        TextureDatasetSettings: Validated texture dataset settings.

    Raises:
        ValueError: If a configuration value is invalid.
    """
    if not isinstance(raw_config, typing.Mapping):
        raise ValueError("configuration must be a dictionary")

    input_paths, input_folder = _parse_input_paths(raw_config)
    output_folder_value = raw_config.get("output_folder")
    if output_folder_value is None or len(str(output_folder_value).strip()) == 0:
        raise ValueError("output_folder cannot be None or empty")
    class_name = str(raw_config.get("class_name", "texture")).strip()
    if not class_name:
        raise ValueError("class_name cannot be empty")

    fragment_resolution = int(raw_config.get("fragment_resolution", 32))
    if fragment_resolution < 2:
        raise ValueError("fragment_resolution must be at least 2")
    scale_factors = config_sections.parse_scale_factors(
        raw_config.get("scale_factors", defaults.DEFAULT_SCALE_FACTORS)
    )
    input_margin = max(0, int(raw_config.get("input_margin", 16)))
    input_frame_index = max(0, int(raw_config.get("input_frame_index", 0)))
    image_extensions = config_sections.parse_extensions(
        raw_config.get("image_extensions", defaults.DEFAULT_IMAGE_EXTENSIONS)
    )
    enhancement = config_sections.parse_enhancement(raw_config.get("enhancement"))
    filters = config_sections.parse_filters(raw_config.get("filters"))
    split = config_sections.parse_split(raw_config.get("split"))
    sampling = config_sections.parse_sampling(raw_config.get("sampling"), scale_factors)
    augmentation = config_sections.parse_augmentation(raw_config.get("augmentation"))
    output = config_sections.parse_output(raw_config.get("output"))

    result = texture_settings.TextureDatasetSettings(
        input_paths=input_paths,
        input_folder=input_folder,
        output_folder=str(output_folder_value),
        class_name=class_name,
        fragment_resolution=fragment_resolution,
        scale_factors=scale_factors,
        input_margin=input_margin,
        input_frame_index=input_frame_index,
        image_extensions=image_extensions,
        enhancement=enhancement,
        filters=filters,
        split=split,
        sampling=sampling,
        augmentation=augmentation,
        output=output,
    )
    return result
