"""Block candidate sampling for texture datasets."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import numpy

from aidesign_widgets.libs.textures import features as feature_tools
from aidesign_widgets.libs.textures import positions
from aidesign_widgets.libs.textures.candidates import FragmentCandidate
from aidesign_widgets.libs.textures.settings import FilterSettings


def sample_block_candidates(
    image_array: numpy.ndarray,
    fragment_resolution: int,
    filters: FilterSettings,
    random_generator: numpy.random.Generator,
    per_block: int,
    block_start_y: int,
    block_end_y: int,
    spacing: int,
    role: str,
) -> tuple[list[FragmentCandidate], int]:
    """Sample and filter candidate fragments inside one spatial block.

    Args:
        image_array (numpy.ndarray): Enhanced reduced source image array.
        fragment_resolution (int): Fragment height and width in pixels.
        filters (FilterSettings): Fragment quality filter settings.
        random_generator (numpy.random.Generator): Random number generator.
        per_block (int): Requested fragment count for the block.
        block_start_y (int): Block start row in the reduced image.
        block_end_y (int): Block end row in the reduced image.
        spacing (int): Initial position spacing.
        role (str): Dataset split role.

    Returns:
        tuple[list[FragmentCandidate], int]: Valid candidates and rejected candidate count.
    """
    reduced_width = image_array.shape[1]
    minimum_x_position = 0
    maximum_x_position = reduced_width - fragment_resolution
    minimum_y_position = int(block_start_y)
    maximum_y_position = int(block_end_y) - fragment_resolution
    if maximum_y_position < minimum_y_position or maximum_x_position < minimum_x_position or per_block <= 0:
        return [], 0

    pool_count = per_block if role != "train" else max(per_block * 3, per_block + 30)
    sampled_positions = positions.sample_positions_with_fallback(
        random_generator,
        minimum_x_position,
        maximum_x_position,
        minimum_y_position,
        maximum_y_position,
        pool_count,
        spacing,
    )
    candidates: list[FragmentCandidate] = []
    existing_positions: set[tuple[int, int]] = set()
    rejected_count = 0
    for x_position, y_position in sampled_positions:
        fragment = image_array[
            y_position : y_position + fragment_resolution,
            x_position : x_position + fragment_resolution,
        ]
        fragment_features = feature_tools.compute_fragment_features(fragment)
        if not feature_tools.is_valid_fragment(fragment_features, filters):
            rejected_count += 1
            continue
        existing_positions.add((x_position, y_position))
        candidates.append(FragmentCandidate(x_position, y_position, fragment, fragment_features))

    if len(candidates) < per_block:
        extra_positions = positions.sample_positions_with_fallback(
            random_generator,
            minimum_x_position,
            maximum_x_position,
            minimum_y_position,
            maximum_y_position,
            per_block - len(candidates),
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
            fragment_features = feature_tools.compute_fragment_features(fragment)
            if not feature_tools.is_valid_fragment(fragment_features, filters):
                rejected_count += 1
                continue
            existing_positions.add(position)
            candidates.append(FragmentCandidate(x_position, y_position, fragment, fragment_features))
    return candidates, rejected_count
