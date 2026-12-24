"""Settings data structures for texture dataset building."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import dataclasses
import typing

SUPPORTED_ROLES = ("train", "val", "test")
"""Supported dataset split roles."""


@dataclasses.dataclass(frozen=True)
class EnhancementSettings:
    """Feature enhancement settings.

    Attributes:
        enabled (bool): Whether to apply feature enhancement.
        pivot_color (tuple[float, float, float]): Red, green, and blue pivot values.
        contrast_factor (float): Multiplier for channel deviations around the pivot.
        target_mean (float): Target mean value for each output channel.
        unsharp_radius (float): Gaussian blur radius for the unsharp mask.
        unsharp_percent (int): Unsharp mask strength percentage.
        unsharp_threshold (int): Minimum brightness difference for sharpening.
    """

    enabled: bool
    pivot_color: tuple[float, float, float]
    contrast_factor: float
    target_mean: float
    unsharp_radius: float
    unsharp_percent: int
    unsharp_threshold: int


@dataclasses.dataclass(frozen=True)
class FilterSettings:
    """Fragment quality filter settings.

    Attributes:
        minimum_luminance_mean (float): Minimum fragment luminance mean.
        maximum_luminance_mean (float): Maximum fragment luminance mean.
        flat_luminance_standard_deviation (float): Flat fragment luminance standard deviation limit.
        flat_gradient_mean (float): Flat fragment gradient mean limit.
        dark_luminance_threshold (float): Dark pixel luminance threshold.
        dark_luminance_standard_deviation (float): Dark speck fragment luminance standard deviation limit.
        maximum_warmth_mean (float): Maximum fragment red-minus-blue mean.
    """

    minimum_luminance_mean: float
    maximum_luminance_mean: float
    flat_luminance_standard_deviation: float
    flat_gradient_mean: float
    dark_luminance_threshold: float
    dark_luminance_standard_deviation: float
    maximum_warmth_mean: float


@dataclasses.dataclass(frozen=True)
class SplitSettings:
    """Spatial split settings.

    Attributes:
        block_count (int): Number of spatial blocks per source image.
        block_roles (tuple[str, ...]): Role for each spatial block.
        role_shift_per_scan (int): Role pattern rotation between source images.
    """

    block_count: int
    block_roles: tuple[str, ...]
    role_shift_per_scan: int


@dataclasses.dataclass(frozen=True)
class SamplingSettings:
    """Fragment sampling settings.

    Attributes:
        manual_seed (typing.Union[int, None]): Optional random seed.
        vein_rich_fraction (float): Training fraction selected from vein-rich candidates.
        vein_rich_quantile (float): Interest score quantile for vein-rich candidates.
        quotas (dict[str, dict[str, int]]): Requested base fragment count by role and scale factor.
        spacing (dict[str, dict[str, int]]): Initial position spacing by role and scale factor.
    """

    manual_seed: typing.Union[int, None]
    vein_rich_fraction: float
    vein_rich_quantile: float
    quotas: dict[str, dict[str, int]]
    spacing: dict[str, dict[str, int]]


@dataclasses.dataclass(frozen=True)
class AugmentationSettings:
    """Fragment augmentation settings.

    Attributes:
        dihedral (bool): Whether to save all eight dihedral variants for training fragments.
    """

    dihedral: bool


@dataclasses.dataclass(frozen=True)
class OutputSettings:
    """Dataset output settings.

    Attributes:
        compress_level (int): PNG compression level in the range 0 through 9.
        preview_patch_count (int): Maximum preview fragment count per split.
        preview_scale (int): Integer preview scaling factor.
        save_previews (bool): Whether to save preview sheets.
    """

    compress_level: int
    preview_patch_count: int
    preview_scale: int
    save_previews: bool


@dataclasses.dataclass(frozen=True)
class TextureDatasetSettings:
    """Complete texture dataset settings.

    Attributes:
        input_paths (tuple[str, ...]): Source image files or folders.
        input_folder (typing.Union[str, None]): Optional additional source image folder.
        output_folder (str): Output dataset folder.
        class_name (str): Class subfolder name inside each split folder.
        fragment_resolution (int): Fragment height and width in pixels.
        scale_factors (tuple[int, ...]): Integer area-reduction factors.
        input_margin (int): Source image margin in native pixels to crop before reduction.
        input_frame_index (int): Frame index for multi-frame source images.
        image_extensions (tuple[str, ...]): Supported input folder image extensions.
        enhancement (EnhancementSettings): Feature enhancement settings.
        filters (FilterSettings): Fragment quality filter settings.
        split (SplitSettings): Spatial split settings.
        sampling (SamplingSettings): Fragment sampling settings.
        augmentation (AugmentationSettings): Fragment augmentation settings.
        output (OutputSettings): Dataset output settings.
    """

    input_paths: tuple[str, ...]
    input_folder: typing.Union[str, None]
    output_folder: str
    class_name: str
    fragment_resolution: int
    scale_factors: tuple[int, ...]
    input_margin: int
    input_frame_index: int
    image_extensions: tuple[str, ...]
    enhancement: EnhancementSettings
    filters: FilterSettings
    split: SplitSettings
    sampling: SamplingSettings
    augmentation: AugmentationSettings
    output: OutputSettings
