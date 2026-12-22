"""Spatially spread position sampling primitives."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import numpy


def sample_spread_positions(
    random_generator: numpy.random.Generator,
    minimum_x_position: int,
    maximum_x_position: int,
    minimum_y_position: int,
    maximum_y_position: int,
    count: int,
    spacing: int,
) -> list[tuple[int, int]]:
    """Sample top-left positions with a greedy Chebyshev spacing rule.

    Args:
        random_generator (numpy.random.Generator): Random number generator.
        minimum_x_position (int): Minimum horizontal position.
        maximum_x_position (int): Maximum horizontal position.
        minimum_y_position (int): Minimum vertical position.
        maximum_y_position (int): Maximum vertical position.
        count (int): Requested position count.
        spacing (int): Minimum absolute distance on either axis between positions.

    Returns:
        list[tuple[int, int]]: Sampled positions. May contain fewer than `count` positions.
    """
    if maximum_x_position < minimum_x_position or maximum_y_position < minimum_y_position:
        return []
    if count <= 0 or spacing <= 0:
        return []

    minimum_x = int(minimum_x_position)
    maximum_x = int(maximum_x_position)
    minimum_y = int(minimum_y_position)
    maximum_y = int(maximum_y_position)
    target_count = int(count)
    spacing_value = int(spacing)
    positions: list[tuple[int, int]] = []
    attempts = 0
    maximum_attempts = max(target_count * 400, 2000)

    while len(positions) < target_count and attempts < maximum_attempts:
        attempts += 1
        x_position = int(random_generator.integers(minimum_x, maximum_x + 1))
        y_position = int(random_generator.integers(minimum_y, maximum_y + 1))
        too_close = False
        for previous_x, previous_y in positions:
            if abs(x_position - previous_x) < spacing_value and abs(y_position - previous_y) < spacing_value:
                too_close = True
                break
        if not too_close:
            positions.append((x_position, y_position))
    return positions


def sample_positions_with_fallback(
    random_generator: numpy.random.Generator,
    minimum_x_position: int,
    maximum_x_position: int,
    minimum_y_position: int,
    maximum_y_position: int,
    count: int,
    spacing: int,
) -> list[tuple[int, int]]:
    """Sample positions, relax the spacing, then fill random unique positions.

    Args:
        random_generator (numpy.random.Generator): Random number generator.
        minimum_x_position (int): Minimum horizontal position.
        maximum_x_position (int): Maximum horizontal position.
        minimum_y_position (int): Minimum vertical position.
        maximum_y_position (int): Maximum vertical position.
        count (int): Requested position count.
        spacing (int): Initial minimum spacing.

    Returns:
        list[tuple[int, int]]: Unique positions with at most `count` items.
    """
    if maximum_x_position < minimum_x_position or maximum_y_position < minimum_y_position:
        return []
    if count <= 0:
        return []

    minimum_x = int(minimum_x_position)
    maximum_x = int(maximum_x_position)
    minimum_y = int(minimum_y_position)
    maximum_y = int(maximum_y_position)
    width = maximum_x - minimum_x + 1
    height = maximum_y - minimum_y + 1
    target_count = min(int(count), width * height)
    result: list[tuple[int, int]] = []
    seen: set[tuple[int, int]] = set()
    current_spacing = max(1, int(spacing))

    while len(result) < target_count and current_spacing >= 1:
        needed = target_count - len(result)
        extra = sample_spread_positions(
            random_generator,
            minimum_x,
            maximum_x,
            minimum_y,
            maximum_y,
            needed,
            current_spacing,
        )
        for position in extra:
            if position not in seen:
                seen.add(position)
                result.append(position)
        if len(result) < target_count:
            if current_spacing == 1:
                break
            current_spacing = max(1, current_spacing // 2)

    attempts = 0
    maximum_attempts = max(target_count * 40, 1000)
    while len(result) < target_count and attempts < maximum_attempts:
        attempts += 1
        x_position = int(random_generator.integers(minimum_x, maximum_x + 1))
        y_position = int(random_generator.integers(minimum_y, maximum_y + 1))
        position = (x_position, y_position)
        if position not in seen:
            seen.add(position)
            result.append(position)
    return result
