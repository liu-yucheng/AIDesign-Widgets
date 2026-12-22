"""Texture dataset building orchestration."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import math
import pathlib
import random
import typing

import numpy

from aidesign_widgets.libs import utils
from aidesign_widgets.libs.textures import config as texture_config
from aidesign_widgets.libs.textures import enhancement, naming, output_writer, sampling, selection, sources
from aidesign_widgets.libs.textures import manifest as manifest_tools
from aidesign_widgets.libs.textures.settings import SUPPORTED_ROLES, TextureDatasetSettings


def _find_scale_setting(mapping: dict[str, dict[str, int]], role: str, scale_factor: int, default: int) -> int:
    """Find a per-role and per-scale integer setting.

    Args:
        mapping (dict[str, dict[str, int]]): Scale settings by role and scale factor.
        role (str): Dataset split role.
        scale_factor (int): Scale reduction factor.
        default (int): Default value when no matching setting exists.

    Returns:
        int: Integer setting value.
    """
    role_mapping = mapping.get(role, {})
    result = int(role_mapping.get(str(scale_factor), default))
    return result


def _log_settings(
    settings: TextureDatasetSettings,
    output_path: pathlib.Path,
    seed: int,
    input_image_count: int,
    logs: list[typing.IO],
) -> None:
    """Log the validated building settings.

    Args:
        settings (TextureDatasetSettings): Texture dataset settings.
        output_path (pathlib.Path): Resolved output folder.
        seed (int): Effective random seed.
        input_image_count (int): Source image count.
        logs (list[typing.IO]): Log file objects.
    """
    utils.logln(logs, f"Input paths: {list(settings.input_paths)}")
    utils.logln(logs, f"Input folder: {settings.input_folder}")
    utils.logln(logs, f"Output folder: {output_path}")
    utils.logln(logs, f"Class name: {settings.class_name}")
    utils.logln(logs, f"Fragment resolution: {settings.fragment_resolution}")
    utils.logln(logs, f"Scale factors: {list(settings.scale_factors)}")
    utils.logln(logs, f"Input margin: {settings.input_margin}")
    utils.logln(logs, f"Input frame index: {settings.input_frame_index}")
    utils.logln(logs, f"Feature enhancement enabled: {settings.enhancement.enabled}")
    utils.logln(logs, f"Dihedral augmentation: {settings.augmentation.dihedral}")
    utils.logln(logs, f"Random seed: {seed}")
    utils.logln(logs, f"Source image count: {input_image_count}")


def _create_output_folders(settings: TextureDatasetSettings, output_path: pathlib.Path) -> pathlib.Path:
    """Create the split and preview output folders.

    Args:
        settings (TextureDatasetSettings): Texture dataset settings.
        output_path (pathlib.Path): Output dataset folder.

    Returns:
        pathlib.Path: Preview folder path.
    """
    for role in SUPPORTED_ROLES:
        (output_path / role / settings.class_name).mkdir(parents=True, exist_ok=True)
    preview_path = output_path / "previews"
    if settings.output.save_previews:
        preview_path.mkdir(parents=True, exist_ok=True)
    return preview_path


def _create_statistics(settings: TextureDatasetSettings) -> tuple[dict, dict, dict, dict]:
    """Create initial count, rejection, accumulator, and preview containers.

    Args:
        settings (TextureDatasetSettings): Texture dataset settings.

    Returns:
        tuple[dict, dict, dict, dict]: Counts, rejections, accumulators, and preview fragments.
    """
    counts = {
        role: {
            "base": 0,
            "files": 0,
            "by_scale": {str(scale_factor): 0 for scale_factor in settings.scale_factors},
        }
        for role in SUPPORTED_ROLES
    }
    rejected = {role: 0 for role in SUPPORTED_ROLES}
    accumulators = {role: manifest_tools.FeatureAccumulator() for role in SUPPORTED_ROLES}
    preview_fragments: dict[str, list[numpy.ndarray]] = {role: [] for role in SUPPORTED_ROLES}
    return counts, rejected, accumulators, preview_fragments


def _process_image_scale(
    image_array: numpy.ndarray,
    image_index: int,
    scale_factor: int,
    settings: TextureDatasetSettings,
    random_generator: numpy.random.Generator,
    output_path: pathlib.Path,
    image_name: str,
    counts: dict,
    rejected: dict,
    accumulators: dict,
    preview_fragments: dict,
    state: dict,
) -> None:
    """Process all spatial blocks for one image and one scale factor.

    Args:
        image_array (numpy.ndarray): Enhanced reduced source image array.
        image_index (int): Source image index.
        scale_factor (int): Scale reduction factor.
        settings (TextureDatasetSettings): Texture dataset settings.
        random_generator (numpy.random.Generator): Random number generator.
        output_path (pathlib.Path): Output dataset folder.
        image_name (str): Sanitized source image name.
        counts (dict): Fragment counts by split.
        rejected (dict): Rejected candidate counts by split.
        accumulators (dict): Feature accumulators by split.
        preview_fragments (dict): Preview fragments by split.
        state (dict): Mutable counters for total block counts and saved files.
    """
    reduced_height = image_array.shape[0]
    total_blocks_for_role = state["total_blocks_for_role"]
    default_spacing = state["default_spacing"]
    block_count = settings.split.block_count
    saved_file_count = state["saved_file_count"]

    for block_index in range(block_count):
        role = settings.split.block_roles[
            (block_index + settings.split.role_shift_per_scan * image_index) % block_count
        ]
        quota = _find_scale_setting(settings.sampling.quotas, role, scale_factor, 0)
        if quota <= 0:
            continue
        total_blocks = total_blocks_for_role[role]
        per_block = int(math.ceil(quota / max(total_blocks, 1)))
        if per_block <= 0:
            continue
        block_start_y = int(math.floor(block_index * reduced_height / block_count))
        block_end_y = int(math.floor((block_index + 1) * reduced_height / block_count))
        spacing = _find_scale_setting(settings.sampling.spacing, role, scale_factor, default_spacing)
        candidates, rejected_count = sampling.sample_block_candidates(
            image_array,
            settings.fragment_resolution,
            settings.filters,
            random_generator,
            per_block,
            block_start_y,
            block_end_y,
            spacing,
            role,
        )
        rejected[role] += rejected_count
        if not candidates:
            continue

        selected_items = selection.select_pool_items(
            random_generator,
            candidates,
            per_block,
            role,
            settings.sampling,
        )
        for local_index, candidate in enumerate(selected_items):
            counts[role]["base"] += 1
            counts[role]["by_scale"][str(scale_factor)] += 1
            accumulators[role].add(candidate.features)
            if settings.output.save_previews and len(preview_fragments[role]) < settings.output.preview_patch_count:
                preview_fragments[role].append(candidate.fragment)

            base_name = f"{image_name}_s{scale_factor}_b{block_index:02d}_{local_index:03d}"
            saved_count = output_writer.save_candidate_fragments(
                candidate.fragment,
                role,
                base_name,
                settings,
                output_path,
            )
            counts[role]["files"] += saved_count
            saved_file_count += saved_count
            if saved_file_count % 256 == 0:
                utils.logln(state["logs"], f"-- Saved {saved_file_count} fragment images")
    state["saved_file_count"] = saved_file_count


def build_dataset(settings: TextureDatasetSettings, logs: typing.Iterable[typing.IO]) -> dict:
    """Build a texture dataset from validated settings.

    Args:
        settings (TextureDatasetSettings): Validated texture dataset settings.
        logs (typing.Iterable[typing.IO]): Log file objects.

    Returns:
        dict: Dataset manifest.
    """
    log_list = list(logs)
    utils.logln(log_list, "Started preparation\n-")

    output_path = pathlib.Path(settings.output_folder).resolve()
    input_images = sources.resolve_input_images(
        settings.input_paths,
        settings.input_folder,
        settings.image_extensions,
    )
    image_names = naming.make_unique_image_names(input_images)

    manual_seed = settings.sampling.manual_seed
    if manual_seed is None:
        seed = random.SystemRandom().randint(0, 2**32 - 1)
    else:
        seed = int(manual_seed)
    random_generator = numpy.random.default_rng(seed)

    role_counts_per_image = {role: settings.split.block_roles.count(role) for role in SUPPORTED_ROLES}
    total_blocks_for_role = {role: role_counts_per_image[role] * len(input_images) for role in SUPPORTED_ROLES}
    _log_settings(settings, output_path, seed, len(input_images), log_list)
    preview_path = _create_output_folders(settings, output_path)
    utils.logln(log_list, "-\nCompleted preparation")

    counts, rejected, accumulators, preview_fragments = _create_statistics(settings)
    state = {
        "logs": log_list,
        "total_blocks_for_role": total_blocks_for_role,
        "default_spacing": max(1, settings.fragment_resolution // 4),
        "saved_file_count": 0,
    }

    sources.allow_large_images()
    utils.logln(log_list, "-\nStarted dataset building")

    for image_index, image_path in enumerate(input_images):
        image_name = image_names[image_index]
        utils.logln(
            log_list,
            f"- Started processing image {image_index + 1} / {len(input_images)}: {image_path.name}",
        )
        cropped_image = sources.load_source_image(
            image_path,
            settings.input_frame_index,
            settings.input_margin,
        )

        for scale_factor in settings.scale_factors:
            expected_width = cropped_image.width // scale_factor
            expected_height = cropped_image.height // scale_factor
            if expected_width < settings.fragment_resolution or expected_height < settings.fragment_resolution:
                utils.logln(
                    log_list,
                    f"-- Skipped image {image_path.name} at scale {scale_factor}: reduced size is too small",
                )
                continue
            reduced_image = cropped_image.reduce(scale_factor) if scale_factor > 1 else cropped_image.copy()
            if settings.enhancement.enabled:
                reduced_image = enhancement.enhance_image(reduced_image, settings.enhancement)
            image_array = numpy.asarray(reduced_image, dtype=numpy.uint8)
            _process_image_scale(
                image_array,
                image_index,
                scale_factor,
                settings,
                random_generator,
                output_path,
                image_name,
                counts,
                rejected,
                accumulators,
                preview_fragments,
                state,
            )
            utils.logln(
                log_list,
                f"-- Completed image {image_path.name} at scale {scale_factor}",
            )
        utils.logln(log_list, f"- Completed processing image {image_index + 1} / {len(input_images)}")

    utils.logln(log_list, "-\nCompleted dataset building")
    utils.logln(log_list, "Started finalization\n-")

    if settings.output.save_previews:
        output_writer.save_preview_sheets(settings, preview_fragments, preview_path, log_list)

    manifest = manifest_tools.create_manifest(
        settings,
        seed,
        input_images,
        counts,
        rejected,
        accumulators,
    )
    manifest_location = manifest_tools.write_manifest(output_path, manifest)
    utils.logln(log_list, f"Saved manifest: {manifest_location}")
    for role in SUPPORTED_ROLES:
        utils.logln(
            log_list,
            f"Counts for {role}: base fragments: {counts[role]['base']}, saved files: {counts[role]['files']}",
        )
    utils.logln(log_list, f"Rejected candidates: {rejected}")
    utils.logln(log_list, "-\nCompleted finalization")
    utils.flushlogs(log_list)
    return manifest


def build_texture_dataset(
    config: typing.Mapping[str, typing.Any],
    logs: typing.Iterable[typing.IO],
) -> dict:
    """Validate a raw configuration mapping and build a texture dataset.

    Args:
        config (typing.Mapping[str, typing.Any]): Raw texture dataset configuration.
        logs (typing.Iterable[typing.IO]): Log file objects.

    Returns:
        dict: Dataset manifest.
    """
    settings = texture_config.parse_texture_dataset_config(config)
    result = build_dataset(settings, logs)
    return result
