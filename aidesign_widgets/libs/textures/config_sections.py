"""Configuration section parsing helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import typing

from aidesign_widgets.libs.textures import config_defaults as defaults
from aidesign_widgets.libs.textures import settings as texture_settings


def as_section(values: typing.Any, defaults_section: dict, section_name: str) -> dict:
    """Merge a raw configuration section with default values.

    Args:
        values (typing.Any): Raw section value or None.
        defaults_section (dict): Default section values.
        section_name (str): Section name for error messages.

    Returns:
        dict: Merged section dictionary.

    Raises:
        ValueError: If the raw section is not a dictionary or None.
    """
    result = dict(defaults_section)
    if values is not None:
        if not isinstance(values, dict):
            raise ValueError(f"{section_name} must be a dictionary")
        result.update(values)
    return result


def parse_enhancement(values: typing.Any) -> texture_settings.EnhancementSettings:
    """Parse the enhancement configuration section.

    Args:
        values (typing.Any): Raw enhancement configuration.

    Returns:
        EnhancementSettings: Normalized enhancement settings.

    Raises:
        ValueError: If a value is invalid.
    """
    section = as_section(values, defaults.DEFAULT_ENHANCEMENT, "enhancement")
    pivot_color = tuple(float(value) for value in section["pivot_color"])
    if len(pivot_color) != 3:
        raise ValueError("enhancement.pivot_color must contain three values")
    contrast_factor = float(section["contrast_factor"])
    unsharp_percent = int(section["unsharp_percent"])
    unsharp_threshold = int(section["unsharp_threshold"])
    if contrast_factor < 0.0:
        raise ValueError("enhancement.contrast_factor must not be negative")
    if unsharp_percent < 0:
        raise ValueError("enhancement.unsharp_percent must not be negative")
    if unsharp_threshold < 0:
        raise ValueError("enhancement.unsharp_threshold must not be negative")
    result = texture_settings.EnhancementSettings(
        enabled=bool(section["enabled"]),
        pivot_color=(pivot_color[0], pivot_color[1], pivot_color[2]),
        contrast_factor=contrast_factor,
        target_mean=float(section["target_mean"]),
        unsharp_radius=max(0.0, float(section["unsharp_radius"])),
        unsharp_percent=unsharp_percent,
        unsharp_threshold=unsharp_threshold,
    )
    return result


def parse_filters(values: typing.Any) -> texture_settings.FilterSettings:
    """Parse the filter configuration section.

    Args:
        values (typing.Any): Raw filter configuration.

    Returns:
        FilterSettings: Normalized filter settings.
    """
    section = as_section(values, defaults.DEFAULT_FILTERS, "filters")
    result = texture_settings.FilterSettings(
        minimum_luminance_mean=float(section["minimum_luminance_mean"]),
        maximum_luminance_mean=float(section["maximum_luminance_mean"]),
        flat_luminance_standard_deviation=float(section["flat_luminance_standard_deviation"]),
        flat_gradient_mean=float(section["flat_gradient_mean"]),
        dark_luminance_threshold=float(section["dark_luminance_threshold"]),
        dark_luminance_standard_deviation=float(section["dark_luminance_standard_deviation"]),
        maximum_warmth_mean=float(section["maximum_warmth_mean"]),
    )
    return result


def parse_split(values: typing.Any) -> texture_settings.SplitSettings:
    """Parse the spatial split configuration section.

    Args:
        values (typing.Any): Raw spatial split configuration.

    Returns:
        SplitSettings: Normalized spatial split settings.

    Raises:
        ValueError: If the role pattern is invalid.
    """
    section = as_section(values, defaults.DEFAULT_SPLIT, "split")
    block_roles = tuple(str(role) for role in section["block_roles"])
    block_count = int(section["block_count"])
    role_shift_per_scan = int(section["role_shift_per_scan"])
    if block_count < 1:
        raise ValueError("split.block_count must be a positive integer")
    if len(block_roles) != block_count:
        raise ValueError("split.block_roles length must equal split.block_count")
    for role in block_roles:
        if role not in texture_settings.SUPPORTED_ROLES:
            raise ValueError(f"split.block_roles contains unsupported role: {role}")
    for role in texture_settings.SUPPORTED_ROLES:
        if role not in block_roles:
            raise ValueError(f"split.block_roles must contain the role: {role}")
    if role_shift_per_scan < 0:
        raise ValueError("split.role_shift_per_scan must not be negative")
    result = texture_settings.SplitSettings(
        block_count=block_count,
        block_roles=block_roles,
        role_shift_per_scan=role_shift_per_scan,
    )
    return result


def parse_scale_mapping(values: typing.Any, name: str, minimum_value: int) -> dict[str, dict[str, int]]:
    """Parse a role and scale-factor integer mapping.

    Args:
        values (typing.Any): Raw mapping value.
        name (str): Mapping name for error messages.
        minimum_value (int): Minimum allowed setting value.

    Returns:
        dict[str, dict[str, int]]: Normalized mapping from role names to scale-factor settings.

    Raises:
        ValueError: If a value is invalid.
    """
    if values is None:
        values = {}
    if not isinstance(values, dict):
        raise ValueError(f"{name} must be a dictionary")

    normalized: dict[str, dict[str, int]] = {role: {} for role in texture_settings.SUPPORTED_ROLES}
    for role_key, scale_mapping in values.items():
        role = str(role_key)
        if role not in texture_settings.SUPPORTED_ROLES:
            raise ValueError(f"{name} contains unsupported role: {role}")
        if not isinstance(scale_mapping, dict):
            raise ValueError(f"{name}.{role} must be a dictionary")
        for scale_key, setting_value in scale_mapping.items():
            scale_factor = int(scale_key)
            if scale_factor < 1:
                raise ValueError(f"{name}.{role} scale factors must be positive integers")
            number = int(setting_value)
            if number < minimum_value:
                raise ValueError(f"{name}.{role} values must be at least {minimum_value}")
            normalized[role][str(scale_factor)] = number
    return normalized


def parse_sampling(values: typing.Any, scale_factors: tuple[int, ...]) -> texture_settings.SamplingSettings:
    """Parse the sampling configuration section.

    Args:
        values (typing.Any): Raw sampling configuration.
        scale_factors (tuple[int, ...]): Configured scale factors.

    Returns:
        SamplingSettings: Normalized sampling settings.

    Raises:
        ValueError: If a sampling value is invalid or requests no fragments.
    """
    section = as_section(values, defaults.DEFAULT_SAMPLING, "sampling")
    manual_seed_value = section["manual_seed"]
    manual_seed = None if manual_seed_value is None else int(manual_seed_value)
    vein_rich_fraction = float(section["vein_rich_fraction"])
    vein_rich_quantile = float(section["vein_rich_quantile"])
    if vein_rich_fraction < 0.0 or vein_rich_fraction > 1.0:
        raise ValueError("sampling.vein_rich_fraction must be in the range 0 through 1")
    if vein_rich_quantile < 0.0 or vein_rich_quantile > 1.0:
        raise ValueError("sampling.vein_rich_quantile must be in the range 0 through 1")
    quotas = parse_scale_mapping(section["quotas"], "sampling.quotas", 0)
    spacing = parse_scale_mapping(section["spacing"], "sampling.spacing", 1)
    requested_total = 0
    for role in texture_settings.SUPPORTED_ROLES:
        for scale_factor in scale_factors:
            requested_total += quotas.get(role, {}).get(str(scale_factor), 0)
    if requested_total <= 0:
        raise ValueError("sampling.quotas must request at least one fragment for a configured scale factor")
    result = texture_settings.SamplingSettings(
        manual_seed=manual_seed,
        vein_rich_fraction=vein_rich_fraction,
        vein_rich_quantile=vein_rich_quantile,
        quotas=quotas,
        spacing=spacing,
    )
    return result


def parse_augmentation(values: typing.Any) -> texture_settings.AugmentationSettings:
    """Parse the augmentation configuration section.

    Args:
        values (typing.Any): Raw augmentation configuration.

    Returns:
        AugmentationSettings: Normalized augmentation settings.
    """
    section = as_section(values, {"dihedral": True}, "augmentation")
    result = texture_settings.AugmentationSettings(dihedral=bool(section["dihedral"]))
    return result


def parse_output(values: typing.Any) -> texture_settings.OutputSettings:
    """Parse the output configuration section.

    Args:
        values (typing.Any): Raw output configuration.

    Returns:
        OutputSettings: Normalized output settings.
    """
    section = as_section(values, defaults.DEFAULT_OUTPUT, "output")
    result = texture_settings.OutputSettings(
        compress_level=max(0, min(9, int(section["compress_level"]))),
        preview_patch_count=max(0, int(section["preview_patch_count"])),
        preview_scale=max(1, int(section["preview_scale"])),
        save_previews=bool(section["save_previews"]),
    )
    return result


def parse_scale_factors(values: typing.Any) -> tuple[int, ...]:
    """Parse scale factors into a unique positive integer tuple.

    Args:
        values (typing.Any): Raw scale factor list.

    Returns:
        tuple[int, ...]: Unique scale factors in input order.

    Raises:
        ValueError: If the list is empty or contains a non-positive value.
    """
    if not isinstance(values, (list, tuple)) or len(values) == 0:
        raise ValueError("scale_factors must be a non-empty list")
    scale_factors = tuple(dict.fromkeys(int(value) for value in values))
    if any(value < 1 for value in scale_factors):
        raise ValueError("scale_factors must contain positive integers")
    return scale_factors


def parse_extensions(values: typing.Any) -> tuple[str, ...]:
    """Parse and normalize image file extensions.

    Args:
        values (typing.Any): Raw extension list.

    Returns:
        tuple[str, ...]: Normalized extensions that start with a dot.

    Raises:
        ValueError: If the list is empty.
    """
    if not isinstance(values, (list, tuple)) or len(values) == 0:
        raise ValueError("image_extensions must be a non-empty list")
    normalized: list[str] = []
    for extension in values:
        value = str(extension).lower()
        if value and not value.startswith("."):
            value = "." + value
        if value:
            normalized.append(value)
    if not normalized:
        raise ValueError("image_extensions must contain at least one extension")
    return tuple(dict.fromkeys(normalized))
