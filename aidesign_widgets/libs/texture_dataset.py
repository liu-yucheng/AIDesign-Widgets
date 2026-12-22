"""Texture dataset builder.

This module builds a multi-scale, feature-enhanced, spatially split, stratified, and
dihedrally augmented texture dataset in ImageFolder layout from large source images.
"""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import datetime
import json
import math
import pathlib
import random
import re
import sys
import typing

import numpy
from PIL import Image

from aidesign_widgets.libs import image_features, utils

DEFAULT_BLOCK_ROLES = ["train", "train", "val", "train", "test", "train", "train"]
"""Default spatial block role pattern."""

DEFAULT_ENHANCEMENT = {
    "enabled": True,
    "pivot_color": [172.5, 170.5, 158.5],
    "contrast_factor": 2.2,
    "target_mean": 128.0,
    "unsharp_radius": 1.2,
    "unsharp_percent": 85,
    "unsharp_threshold": 2,
}
"""Default feature enhancement configuration."""

DEFAULT_FILTERS = {
    "minimum_luminance_mean": 95.0,
    "maximum_luminance_mean": 225.0,
    "flat_luminance_standard_deviation": 0.7,
    "flat_gradient_mean": 0.2,
    "dark_luminance_threshold": 60.0,
    "dark_luminance_standard_deviation": 4.0,
    "maximum_warmth_mean": 150.0,
}
"""Default fragment quality filter configuration."""

DEFAULT_IMAGE_EXTENSIONS = [".bmp", ".jpeg", ".jpg", ".png", ".tif", ".tiff"]
"""Default supported image file extensions."""

DEFAULT_OUTPUT = {
    "compress_level": 3,
    "preview_patch_count": 144,
    "preview_scale": 4,
    "save_previews": True,
}
"""Default output configuration."""

DEFAULT_SCALE_FACTORS = [8, 16, 32, 64]
"""Default multi-scale reduction factors."""

DEFAULT_SPLIT = {
    "block_count": 7,
    "block_roles": list(DEFAULT_BLOCK_ROLES),
    "role_shift_per_scan": 2,
}
"""Default spatial split configuration."""

SUPPORTED_ROLES = ("train", "val", "test")
"""Supported dataset split roles."""


def _merge_section(values: typing.Any, defaults: dict) -> dict:
    """Merge a configuration section with default values.

    Args:
        values (typing.Any): Section value or None.
        defaults (dict): Default section values.

    Returns:
        dict: Merged section dictionary.
    """
    result = dict(defaults)
    if values is not None:
        if not isinstance(values, dict):
            raise ValueError("configuration section must be a dictionary")
        result.update(values)
    return result


def _parse_enhancement(values: typing.Any) -> dict:
    """Parse the enhancement configuration section.

    Args:
        values (typing.Any): Raw enhancement configuration.

    Returns:
        dict: Normalized enhancement configuration.

    Raises:
        ValueError: If a value is invalid.
    """
    section = _merge_section(values, DEFAULT_ENHANCEMENT)
    pivot_color = [float(value) for value in section["pivot_color"]]
    if len(pivot_color) != 3:
        raise ValueError("pivot_color must contain three values")
    contrast_factor = float(section["contrast_factor"])
    unsharp_percent = int(section["unsharp_percent"])
    unsharp_threshold = int(section["unsharp_threshold"])
    if contrast_factor < 0.0:
        raise ValueError("contrast_factor must not be negative")
    if unsharp_percent < 0:
        raise ValueError("unsharp_percent must not be negative")
    if unsharp_threshold < 0:
        raise ValueError("unsharp_threshold must not be negative")
    result = {
        "enabled": bool(section["enabled"]),
        "pivot_color": pivot_color,
        "contrast_factor": contrast_factor,
        "target_mean": float(section["target_mean"]),
        "unsharp_radius": max(0.0, float(section["unsharp_radius"])),
        "unsharp_percent": unsharp_percent,
        "unsharp_threshold": unsharp_threshold,
    }
    return result


def _parse_filters(values: typing.Any) -> dict:
    """Parse the filter configuration section.

    Args:
        values (typing.Any): Raw filter configuration.

    Returns:
        dict: Normalized filter configuration.
    """
    section = _merge_section(values, DEFAULT_FILTERS)
    result = {key: float(section[key]) for key in DEFAULT_FILTERS}
    return result


def _parse_split(values: typing.Any) -> dict:
    """Parse the spatial split configuration section.

    Args:
        values (typing.Any): Raw spatial split configuration.

    Returns:
        dict: Normalized spatial split configuration.

    Raises:
        ValueError: If the role pattern is invalid.
    """
    section = _merge_section(values, DEFAULT_SPLIT)
    block_roles = [str(role) for role in section["block_roles"]]
    block_count = int(section["block_count"])
    role_shift_per_scan = int(section["role_shift_per_scan"])
    if block_count < 1:
        raise ValueError("block_count must be a positive integer")
    if len(block_roles) != block_count:
        raise ValueError("block_roles length must equal block_count")
    for role in block_roles:
        if role not in SUPPORTED_ROLES:
            raise ValueError(f"unsupported block role: {role}")
    for role in SUPPORTED_ROLES:
        if role not in block_roles:
            raise ValueError(f"block_roles must contain the role: {role}")
    if role_shift_per_scan < 0:
        raise ValueError("role_shift_per_scan must not be negative")
    result = {
        "block_count": block_count,
        "block_roles": block_roles,
        "role_shift_per_scan": role_shift_per_scan,
    }
    return result


def _parse_sampling(values: typing.Any) -> dict:
    """Parse the sampling configuration section.

    Args:
        values (typing.Any): Raw sampling configuration.

    Returns:
        dict: Normalized sampling configuration.

    Raises:
        ValueError: If a sampling value is invalid.
    """
    defaults = {
        "manual_seed": None,
        "vein_rich_fraction": 0.30,
        "vein_rich_quantile": 0.70,
        "quotas": {},
        "spacing": {},
    }
    section = _merge_section(values, defaults)
    manual_seed_value = section["manual_seed"]
    manual_seed = None if manual_seed_value is None else int(manual_seed_value)
    vein_rich_fraction = float(section["vein_rich_fraction"])
    vein_rich_quantile = float(section["vein_rich_quantile"])
    if vein_rich_fraction < 0.0 or vein_rich_fraction > 1.0:
        raise ValueError("vein_rich_fraction must be in the range 0 through 1")
    if vein_rich_quantile < 0.0 or vein_rich_quantile > 1.0:
        raise ValueError("vein_rich_quantile must be in the range 0 through 1")
    quotas = section["quotas"]
    spacing = section["spacing"]
    if not isinstance(quotas, dict):
        raise ValueError("quotas must be a dictionary")
    if not isinstance(spacing, dict):
        raise ValueError("spacing must be a dictionary")
    result = {
        "manual_seed": manual_seed,
        "vein_rich_fraction": vein_rich_fraction,
        "vein_rich_quantile": vein_rich_quantile,
        "quotas": quotas,
        "spacing": spacing,
    }
    return result


def _parse_augmentation(values: typing.Any) -> dict:
    """Parse the augmentation configuration section.

    Args:
        values (typing.Any): Raw augmentation configuration.

    Returns:
        dict: Normalized augmentation configuration.
    """
    section = _merge_section(values, {"dihedral": True})
    result = {"dihedral": bool(section["dihedral"])}
    return result


def _parse_output(values: typing.Any) -> dict:
    """Parse the output configuration section.

    Args:
        values (typing.Any): Raw output configuration.

    Returns:
        dict: Normalized output configuration.
    """
    section = _merge_section(values, DEFAULT_OUTPUT)
    result = {
        "compress_level": max(0, min(9, int(section["compress_level"]))),
        "preview_patch_count": max(0, int(section["preview_patch_count"])),
        "preview_scale": max(1, int(section["preview_scale"])),
        "save_previews": bool(section["save_previews"]),
    }
    return result


def _find_scale_setting(mapping: dict, role: str, scale_factor: int, default: int) -> int:
    """Find a per-role and per-scale integer setting.

    Args:
        mapping (dict): Mapping from role names to scale-factor mappings.
        role (str): Dataset split role.
        scale_factor (int): Scale reduction factor.
        default (int): Default value when the mapping has no matching item.

    Returns:
        int: Integer setting value.
    """
    role_mapping = mapping.get(role, {})
    if not isinstance(role_mapping, dict):
        return int(default)
    for key in (str(scale_factor), scale_factor):
        if key in role_mapping:
            return int(role_mapping[key])
    return int(default)


def _sanitize_name(name: str) -> str:
    """Sanitize a source image name for use in output file names.

    Args:
        name (str): Source image name.

    Returns:
        str: Sanitized name that contains only letters, digits, dashes, and underscores.
    """
    result = re.sub(r"[^0-9A-Za-z_-]+", "-", str(name)).strip("-")
    if not result:
        result = "image"
    return result


def _resolve_input_images(input_path: pathlib.Path, extensions: typing.Sequence[str]) -> list[pathlib.Path]:
    """Resolve sorted input image paths that match the supported extensions.

    Args:
        input_path (pathlib.Path): Input folder path.
        extensions (typing.Sequence[str]): Supported file extensions.

    Returns:
        list[pathlib.Path]: Sorted input image paths.

    Raises:
        ValueError: If the folder does not exist or contains no supported images.
    """
    if not input_path.is_dir():
        raise ValueError(f"input_folder is not a directory: {input_path}")
    normalized_extensions = []
    for extension in extensions:
        value = str(extension).lower()
        if value and not value.startswith("."):
            value = "." + value
        if value:
            normalized_extensions.append(value)
    if not normalized_extensions:
        raise ValueError("image_extensions must contain at least one extension")
    extension_set = set(normalized_extensions)
    images = sorted(path for path in input_path.iterdir() if path.is_file() and path.suffix.lower() in extension_set)
    if not images:
        raise ValueError(f"input_folder contains no supported images: {input_path}")
    return images


def _select_pool_items(
    random_generator: numpy.random.Generator,
    pool: list[tuple[int, int, numpy.ndarray, dict[str, float]]],
    count: int,
    role: str,
    sampling: dict,
) -> list[tuple[int, int, numpy.ndarray, dict[str, float]]]:
    """Select pool items with optional vein-rich stratification for the training role.

    Args:
        random_generator (numpy.random.Generator): Random number generator.
        pool (list): Candidate items with position, fragment, and feature data.
        count (int): Requested item count.
        role (str): Dataset split role.
        sampling (dict): Normalized sampling configuration.

    Returns:
        list: Selected candidate items.
    """
    target_count = min(int(count), len(pool))
    if target_count <= 0:
        return []
    if role != "train":
        order = random_generator.permutation(len(pool))
        return [pool[int(index)] for index in order[:target_count]]

    scores = numpy.asarray([item[3]["interest_score"] for item in pool], dtype=numpy.float64)
    threshold = float(numpy.quantile(scores, sampling["vein_rich_quantile"]))
    rich_indices = [index for index, item in enumerate(pool) if item[3]["interest_score"] >= threshold]
    regular_indices = [index for index, item in enumerate(pool) if item[3]["interest_score"] < threshold]
    rich_count = min(int(round(target_count * sampling["vein_rich_fraction"])), len(rich_indices))
    regular_count = target_count - rich_count
    if regular_count > len(regular_indices):
        regular_count = len(regular_indices)
        rich_count = min(len(rich_indices), target_count - regular_count)

    selected_indices: list[int] = []
    if rich_count > 0:
        order = random_generator.permutation(len(rich_indices))
        selected_indices.extend(rich_indices[int(order[index])] for index in range(rich_count))
    if regular_count > 0:
        order = random_generator.permutation(len(regular_indices))
        selected_indices.extend(regular_indices[int(order[index])] for index in range(regular_count))
    if len(selected_indices) < target_count:
        selected_set = set(selected_indices)
        remaining = [index for index in range(len(pool)) if index not in selected_set]
        order = random_generator.permutation(len(remaining))
        missing = target_count - len(selected_indices)
        selected_indices.extend(remaining[int(order[index])] for index in range(missing))
    result = [pool[int(index)] for index in selected_indices[:target_count]]
    return result


def build_texture_dataset(config: dict, logs: typing.Iterable[typing.IO]) -> dict:
    """Build a texture dataset from a configuration dictionary.

    Args:
        config (dict): Texture dataset configuration.
        logs (typing.Iterable[typing.IO]): Log file objects.

    Returns:
        dict: Dataset manifest.

    Raises:
        ValueError: If the configuration is invalid.
    """
    log_list = list(logs)
    utils.logln(log_list, "Started preparation\n-")

    input_value = config.get("input_folder")
    output_value = config.get("output_folder")
    if input_value is None:
        raise ValueError("input_folder cannot be None")
    if output_value is None:
        raise ValueError("output_folder cannot be None")
    input_path = pathlib.Path(str(input_value)).resolve()
    output_path = pathlib.Path(str(output_value)).resolve()
    class_name = str(config.get("class_name", "texture")).strip()
    if not class_name:
        raise ValueError("class_name cannot be empty")

    fragment_resolution = int(config.get("fragment_resolution", 32))
    if fragment_resolution < 2:
        raise ValueError("fragment_resolution must be at least 2")
    scale_factors = [int(value) for value in config.get("scale_factors", DEFAULT_SCALE_FACTORS)]
    scale_factors = list(dict.fromkeys(scale_factors))
    if not scale_factors or any(value < 1 for value in scale_factors):
        raise ValueError("scale_factors must contain positive integers")
    input_margin = max(0, int(config.get("input_margin", 16)))
    extensions = config.get("image_extensions", DEFAULT_IMAGE_EXTENSIONS)
    if not isinstance(extensions, list) or not extensions:
        raise ValueError("image_extensions must be a non-empty list")

    enhancement = _parse_enhancement(config.get("enhancement"))
    filters = _parse_filters(config.get("filters"))
    split = _parse_split(config.get("split"))
    sampling = _parse_sampling(config.get("sampling"))
    augmentation = _parse_augmentation(config.get("augmentation"))
    output_config = _parse_output(config.get("output"))

    manual_seed = sampling["manual_seed"]
    if manual_seed is None:
        seed = random.SystemRandom().randint(0, 2**32 - 1)
    else:
        seed = int(manual_seed)
    random_generator = numpy.random.default_rng(seed)

    input_images = _resolve_input_images(input_path, extensions)
    role_counts_per_image = {role: split["block_roles"].count(role) for role in SUPPORTED_ROLES}
    total_blocks_for_role = {role: role_counts_per_image[role] * len(input_images) for role in SUPPORTED_ROLES}
    default_spacing = max(1, fragment_resolution // 4)
    total_quota = 0
    for role in SUPPORTED_ROLES:
        for scale_factor in scale_factors:
            total_quota += _find_scale_setting(sampling["quotas"], role, scale_factor, 0)
    if total_quota <= 0:
        raise ValueError("sampling quotas must request at least one fragment")

    utils.logln(log_list, f"Input folder: {input_path}")
    utils.logln(log_list, f"Output folder: {output_path}")
    utils.logln(log_list, f"Class name: {class_name}")
    utils.logln(log_list, f"Fragment resolution: {fragment_resolution}")
    utils.logln(log_list, f"Scale factors: {scale_factors}")
    utils.logln(log_list, f"Input margin: {input_margin}")
    utils.logln(log_list, f"Feature enhancement enabled: {enhancement['enabled']}")
    utils.logln(log_list, f"Dihedral augmentation: {augmentation['dihedral']}")
    utils.logln(log_list, f"Random seed: {seed}")
    utils.logln(log_list, f"Source image count: {len(input_images)}")

    for role in SUPPORTED_ROLES:
        (output_path / role / class_name).mkdir(parents=True, exist_ok=True)
    preview_path = output_path / "previews"
    if output_config["save_previews"]:
        preview_path.mkdir(parents=True, exist_ok=True)
    utils.logln(log_list, "-\nCompleted preparation")

    stats = {
        role: {
            "base": 0,
            "files": 0,
            "by_scale": {str(scale_factor): 0 for scale_factor in scale_factors},
        }
        for role in SUPPORTED_ROLES
    }
    rejected_counts = {role: 0 for role in SUPPORTED_ROLES}
    feature_records = {
        role: {
            "count": 0,
            "luminance_standard_deviation": 0.0,
            "gradient_mean": 0.0,
            "warmth_mean": 0.0,
            "chroma_standard_deviation": 0.0,
            "interest_scores": [],
        }
        for role in SUPPORTED_ROLES
    }
    preview_fragments: dict[str, list[numpy.ndarray]] = {role: [] for role in SUPPORTED_ROLES}

    Image.MAX_IMAGE_PIXELS = 65535 * 65535
    utils.logln(log_list, "-\nStarted dataset building")
    saved_file_count = 0
    block_count = split["block_count"]
    block_roles = split["block_roles"]

    for image_index, image_path in enumerate(input_images):
        image_name = _sanitize_name(image_path.stem)
        utils.logln(log_list, f"- Started processing image {image_index + 1} / {len(input_images)}: {image_path.name}")
        with Image.open(image_path) as source_image:
            width, height = source_image.size
            margin = min(input_margin, max(0, (min(width, height) - 1) // 2))
            crop_box = (margin, margin, width - margin, height - margin)
            cropped_image = source_image.crop(crop_box).convert("RGB")

        for scale_factor in scale_factors:
            expected_width = cropped_image.width // scale_factor
            expected_height = cropped_image.height // scale_factor
            if expected_width < fragment_resolution or expected_height < fragment_resolution:
                utils.logln(
                    log_list,
                    f"-- Skipped image {image_name} at scale {scale_factor}: reduced size is too small",
                )
                continue
            reduced_image = cropped_image.reduce(scale_factor) if scale_factor > 1 else cropped_image.copy()
            if enhancement["enabled"]:
                reduced_image = image_features.enhance_image(
                    reduced_image,
                    enhancement["pivot_color"],
                    enhancement["contrast_factor"],
                    enhancement["target_mean"],
                    enhancement["unsharp_radius"],
                    enhancement["unsharp_percent"],
                    enhancement["unsharp_threshold"],
                )
            image_array = numpy.asarray(reduced_image, dtype=numpy.uint8)
            reduced_height, reduced_width = image_array.shape[0], image_array.shape[1]

            for block_index in range(block_count):
                role = block_roles[(block_index + split["role_shift_per_scan"] * image_index) % block_count]
                quota = _find_scale_setting(sampling["quotas"], role, scale_factor, 0)
                if quota <= 0:
                    continue
                total_blocks = total_blocks_for_role[role]
                per_block = int(math.ceil(quota / max(total_blocks, 1)))
                if per_block <= 0:
                    continue
                block_start_y = int(math.floor(block_index * reduced_height / block_count))
                block_end_y = int(math.floor((block_index + 1) * reduced_height / block_count))
                minimum_x_position = 0
                maximum_x_position = reduced_width - fragment_resolution
                minimum_y_position = block_start_y
                maximum_y_position = block_end_y - fragment_resolution
                if maximum_y_position < minimum_y_position or maximum_x_position < minimum_x_position:
                    continue
                spacing = _find_scale_setting(sampling["spacing"], role, scale_factor, default_spacing)
                pool_count = per_block if role != "train" else max(per_block * 3, per_block + 30)
                positions = image_features.sample_positions_with_fallback(
                    random_generator,
                    minimum_x_position,
                    maximum_x_position,
                    minimum_y_position,
                    maximum_y_position,
                    pool_count,
                    spacing,
                )
                pool: list[tuple[int, int, numpy.ndarray, dict[str, float]]] = []
                existing_positions: set[tuple[int, int]] = set()
                for x_position, y_position in positions:
                    fragment = image_array[
                        y_position : y_position + fragment_resolution,
                        x_position : x_position + fragment_resolution,
                    ]
                    features = image_features.compute_fragment_features(fragment)
                    if not image_features.is_valid_fragment(features, filters):
                        rejected_counts[role] += 1
                        continue
                    existing_positions.add((x_position, y_position))
                    pool.append((x_position, y_position, fragment, features))
                if len(pool) < per_block:
                    extra_positions = image_features.sample_positions_with_fallback(
                        random_generator,
                        minimum_x_position,
                        maximum_x_position,
                        minimum_y_position,
                        maximum_y_position,
                        per_block - len(pool),
                        1,
                    )
                    for x_position, y_position in extra_positions:
                        position = (x_position, y_position)
                        if position in existing_positions:
                            continue
                        fragment = image_array[
                            y_position : y_position + fragment_resolution,
                            x_position : x_position + fragment_resolution,
                        ]
                        features = image_features.compute_fragment_features(fragment)
                        if not image_features.is_valid_fragment(features, filters):
                            rejected_counts[role] += 1
                            continue
                        existing_positions.add(position)
                        pool.append((x_position, y_position, fragment, features))
                if not pool:
                    continue

                selected_items = _select_pool_items(random_generator, pool, per_block, role, sampling)
                for local_index, (_, _, fragment, features) in enumerate(selected_items):
                    stats[role]["base"] += 1
                    stats[role]["by_scale"][str(scale_factor)] += 1
                    feature_record = feature_records[role]
                    feature_record["count"] += 1
                    feature_record["luminance_standard_deviation"] += features["luminance_standard_deviation"]
                    feature_record["gradient_mean"] += features["gradient_mean"]
                    feature_record["warmth_mean"] += features["warmth_mean"]
                    feature_record["chroma_standard_deviation"] += features["chroma_standard_deviation"]
                    feature_record["interest_scores"].append(features["interest_score"])
                    if (
                        output_config["save_previews"]
                        and len(preview_fragments[role]) < output_config["preview_patch_count"]
                    ):
                        preview_fragments[role].append(fragment)

                    base_name = f"{image_name}_s{scale_factor}_b{block_index:02d}_{local_index:03d}"
                    if role == "train" and augmentation["dihedral"]:
                        variants = image_features.make_dihedral_variants(fragment)
                        for augmentation_index, variant in enumerate(variants):
                            location = output_path / "train" / class_name / f"{base_name}_a{augmentation_index}.png"
                            image_features.save_fragment_image(variant, location, output_config["compress_level"])
                            stats[role]["files"] += 1
                            saved_file_count += 1
                    else:
                        location = output_path / role / class_name / f"{base_name}.png"
                        image_features.save_fragment_image(fragment, location, output_config["compress_level"])
                        stats[role]["files"] += 1
                        saved_file_count += 1

                    if saved_file_count % 256 == 0:
                        utils.logln(log_list, f"-- Saved {saved_file_count} fragment images")
            utils.logln(
                log_list,
                f"-- Completed image {image_name} at scale {scale_factor}",
            )
        utils.logln(log_list, f"- Completed processing image {image_index + 1} / {len(input_images)}")

    utils.logln(log_list, "-\nCompleted dataset building")
    utils.logln(log_list, "Started finalization\n-")

    if output_config["save_previews"]:
        columns = max(1, int(math.ceil(math.sqrt(max(1, output_config["preview_patch_count"])))))
        for role in SUPPORTED_ROLES:
            sheet = image_features.build_preview_sheet(
                preview_fragments[role],
                columns,
                output_config["preview_scale"],
            )
            location = preview_path / f"{role}_preview.png"
            image_features.save_fragment_image(sheet, location, output_config["compress_level"])
            utils.logln(log_list, f"Saved preview: {location}")

    feature_summary: dict[str, dict[str, float]] = {}
    for role in SUPPORTED_ROLES:
        record = feature_records[role]
        count = int(record["count"])
        if count > 0:
            interest_scores = numpy.asarray(record["interest_scores"], dtype=numpy.float64)
            feature_summary[role] = {
                "luminance_standard_deviation_mean": float(record["luminance_standard_deviation"] / count),
                "gradient_mean": float(record["gradient_mean"] / count),
                "warmth_mean": float(record["warmth_mean"] / count),
                "chroma_standard_deviation_mean": float(record["chroma_standard_deviation"] / count),
                "interest_score_median": float(numpy.quantile(interest_scores, 0.5)),
                "interest_score_p90": float(numpy.quantile(interest_scores, 0.9)),
            }

    manifest = {
        "dataset_name": output_path.name,
        "created_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "random_seed": seed,
        "fragment_resolution": fragment_resolution,
        "fragment_channel_count": 3,
        "source_images": [image_path.name for image_path in input_images],
        "scale_factors": scale_factors,
        "scale_note": "Stack factor s means a fragment covers s * fragment_resolution native pixels per side.",
        "input_margin": input_margin,
        "enhancement": enhancement,
        "filters": filters,
        "split_scheme": split,
        "sampling": sampling,
        "augmentation": {
            "train": "all 8 dihedral symmetries" if augmentation["dihedral"] else "none",
            "val_test": "none",
        },
        "counts": stats,
        "rejected_candidates": rejected_counts,
        "feature_summary": feature_summary,
        "output_layout": {
            "train": f"train/{class_name}/",
            "val": f"val/{class_name}/",
            "test": f"test/{class_name}/",
        },
        "versions": {
            "python": sys.version.split()[0],
            "numpy": numpy.__version__,
            "pillow": Image.__version__,
        },
    }
    manifest_location = output_path / "manifest.json"
    manifest_location.write_text(json.dumps(manifest, indent=4) + "\n", encoding="utf-8")

    utils.logln(log_list, f"Saved manifest: {manifest_location}")
    for role in SUPPORTED_ROLES:
        utils.logln(
            log_list,
            f"Counts for {role}: base fragments: {stats[role]['base']}, saved files: {stats[role]['files']}",
        )
    utils.logln(log_list, f"Rejected candidates: {rejected_counts}")
    utils.logln(log_list, "-\nCompleted finalization")
    utils.flushlogs(log_list)
    return manifest
