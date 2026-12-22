"""Texture dataset fragment and preview writing helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import math
import pathlib
import typing

import numpy

from aidesign_widgets.libs import utils
from aidesign_widgets.libs.textures import augmentation, image_output
from aidesign_widgets.libs.textures import preview as preview_tools
from aidesign_widgets.libs.textures.settings import SUPPORTED_ROLES, TextureDatasetSettings


def save_candidate_fragments(
    candidate_fragment: numpy.ndarray,
    role: str,
    base_name: str,
    settings: TextureDatasetSettings,
    output_path: pathlib.Path,
) -> int:
    """Save one selected candidate fragment and its augmentation variants.

    Args:
        candidate_fragment (numpy.ndarray): Selected RGB fragment array.
        role (str): Dataset split role.
        base_name (str): Base output file name without extension.
        settings (TextureDatasetSettings): Texture dataset settings.
        output_path (pathlib.Path): Output dataset folder.

    Returns:
        int: Saved file count.
    """
    saved_count = 0
    if role == "train" and settings.augmentation.dihedral:
        for augmentation_index, variant in enumerate(augmentation.make_dihedral_variants(candidate_fragment)):
            location = output_path / "train" / settings.class_name / f"{base_name}_a{augmentation_index}.png"
            image_output.save_fragment_image(variant, location, settings.output.compress_level)
            saved_count += 1
    else:
        location = output_path / role / settings.class_name / f"{base_name}.png"
        image_output.save_fragment_image(candidate_fragment, location, settings.output.compress_level)
        saved_count += 1
    return saved_count


def save_preview_sheets(
    settings: TextureDatasetSettings,
    preview_fragments: typing.Mapping[str, list[numpy.ndarray]],
    preview_path: pathlib.Path,
    logs: list[typing.IO],
) -> None:
    """Save split preview sheets.

    Args:
        settings (TextureDatasetSettings): Texture dataset settings.
        preview_fragments (typing.Mapping[str, list[numpy.ndarray]]): Preview fragments by split.
        preview_path (pathlib.Path): Preview folder path.
        logs (list[typing.IO]): Log file objects.
    """
    columns = max(1, int(math.ceil(math.sqrt(max(1, settings.output.preview_patch_count)))))
    for role in SUPPORTED_ROLES:
        sheet = preview_tools.build_preview_sheet(
            preview_fragments[role],
            columns,
            settings.output.preview_scale,
        )
        location = preview_path / f"{role}_preview.png"
        image_output.save_fragment_image(sheet, location, settings.output.compress_level)
        utils.logln(logs, f"Saved preview: {location}")
