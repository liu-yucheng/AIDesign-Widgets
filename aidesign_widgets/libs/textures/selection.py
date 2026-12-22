"""Candidate selection for texture datasets."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import numpy

from aidesign_widgets.libs.textures.candidates import FragmentCandidate
from aidesign_widgets.libs.textures.settings import SamplingSettings


def select_pool_items(
    random_generator: numpy.random.Generator,
    pool: list[FragmentCandidate],
    count: int,
    role: str,
    sampling: SamplingSettings,
) -> list[FragmentCandidate]:
    """Select pool items with vein-rich stratification for the training role.

    Args:
        random_generator (numpy.random.Generator): Random number generator.
        pool (list[FragmentCandidate]): Candidate fragments.
        count (int): Requested candidate count.
        role (str): Dataset split role.
        sampling (SamplingSettings): Fragment sampling settings.

    Returns:
        list[FragmentCandidate]: Selected candidate fragments.
    """
    target_count = min(int(count), len(pool))
    if target_count <= 0:
        return []
    if role != "train":
        order = random_generator.permutation(len(pool))
        return [pool[int(index)] for index in order[:target_count]]

    interest_scores = numpy.asarray([candidate.features.interest_score for candidate in pool], dtype=numpy.float64)
    threshold = float(numpy.quantile(interest_scores, sampling.vein_rich_quantile))
    rich_indices = [index for index, candidate in enumerate(pool) if candidate.features.interest_score >= threshold]
    regular_indices = [index for index, candidate in enumerate(pool) if candidate.features.interest_score < threshold]
    rich_count = min(int(round(target_count * sampling.vein_rich_fraction)), len(rich_indices))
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
