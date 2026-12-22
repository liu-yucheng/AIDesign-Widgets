"""Image feature engineering and augmentation primitives.

This module provides the reusable fragment enhancement, feature scoring, quality filtering,
symmetric augmentation, position sampling, and preview helpers for image dataset preparation.
"""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import math
import typing

import numpy
from PIL import Image, ImageFilter


def enhance_image(
    image: Image.Image,
    pivot_color: typing.Sequence[float],
    contrast_factor: float,
    target_mean: float,
    unsharp_radius: float,
    unsharp_percent: int,
    unsharp_threshold: int,
) -> Image.Image:
    """Apply per-channel contrast stretch, mean re-centering, and unsharp masking.

    The output value of channel `c` is `(value - pivot_color[c]) * contrast_factor + target_mean`.
    The output is clamped to the 8-bit image range before unsharp masking.

    Args:
        image (PIL.Image.Image): Input image.
        pivot_color (typing.Sequence[float]): Red, green, and blue pivot values.
        contrast_factor (float): Multiplier for channel deviations around the pivot.
        target_mean (float): Target mean value for each output channel.
        unsharp_radius (float): Gaussian blur radius for the unsharp mask.
        unsharp_percent (int): Unsharp mask strength percentage.
        unsharp_threshold (int): Minimum brightness difference for sharpening.

    Returns:
        PIL.Image.Image: Enhanced RGB image.

    Raises:
        ValueError: If `pivot_color` does not contain three values.
    """
    pivot = numpy.asarray(pivot_color, dtype=numpy.float32)
    if pivot.shape != (3,):
        raise ValueError("pivot_color must contain three values")

    array = numpy.asarray(image.convert("RGB"), dtype=numpy.float32)
    array = (array - pivot) * float(contrast_factor) + float(target_mean)
    array = numpy.clip(array, 0.0, 255.0).astype(numpy.uint8)
    result = Image.fromarray(array, mode="RGB")
    result = result.filter(
        ImageFilter.UnsharpMask(
            radius=float(unsharp_radius),
            percent=int(unsharp_percent),
            threshold=int(unsharp_threshold),
        )
    )
    return result


def compute_fragment_features(fragment: numpy.ndarray) -> dict[str, float]:
    """Compute quality and interest features for one RGB fragment.

    The interest score is `gradient_mean + 0.15 * warmth_mean + 0.30 * luminance_standard_deviation`.
    The score favors fragments with strong edges, warm mineral color, and luminance variation.

    Args:
        fragment (numpy.ndarray): Fragment array with shape `(height, width, 3)` and `uint8` values.

    Returns:
        dict[str, float]: Fragment feature values.

    Raises:
        ValueError: If the fragment does not have shape `(height, width, 3)` with at least two rows and columns.
    """
    array = numpy.asarray(fragment)
    if array.ndim != 3 or array.shape[2] != 3 or array.shape[0] < 2 or array.shape[1] < 2:
        raise ValueError("fragment must have shape (height, width, 3) with at least 2 rows and columns")

    array = array.astype(numpy.float32)
    red = array[..., 0]
    green = array[..., 1]
    blue = array[..., 2]
    luminance = 0.299 * red + 0.587 * green + 0.114 * blue
    warmth = red - blue
    gradient_x = numpy.diff(luminance, axis=1)
    gradient_y = numpy.diff(luminance, axis=0)
    gradient_mean = float(numpy.mean(numpy.abs(gradient_x)) + numpy.mean(numpy.abs(gradient_y)))
    luminance_standard_deviation = float(numpy.std(luminance))
    warmth_mean = float(numpy.mean(warmth))
    interest_score = gradient_mean + 0.15 * warmth_mean + 0.30 * luminance_standard_deviation
    result = {
        "luminance_mean": float(numpy.mean(luminance)),
        "luminance_standard_deviation": luminance_standard_deviation,
        "luminance_minimum": float(numpy.min(luminance)),
        "luminance_maximum": float(numpy.max(luminance)),
        "gradient_mean": gradient_mean,
        "warmth_mean": warmth_mean,
        "warmth_minimum": float(numpy.min(warmth)),
        "warmth_maximum": float(numpy.max(warmth)),
        "chroma_standard_deviation": float(numpy.std(warmth)),
        "interest_score": interest_score,
    }
    return result


def is_valid_fragment(features: dict[str, float], limits: dict[str, float]) -> bool:
    """Return whether fragment features satisfy the configured quality limits.

    The limits dictionary uses these keys:
    `minimum_luminance_mean`, `maximum_luminance_mean`, `flat_luminance_standard_deviation`,
    `flat_gradient_mean`, `dark_luminance_threshold`, `dark_luminance_standard_deviation`,
    and `maximum_warmth_mean`.

    Args:
        features (dict[str, float]): Fragment feature values.
        limits (dict[str, float]): Quality limit values.

    Returns:
        bool: True when the fragment passes all quality rules.
    """
    if features["luminance_mean"] < limits["minimum_luminance_mean"]:
        return False
    if features["luminance_mean"] > limits["maximum_luminance_mean"]:
        return False
    if (
        features["luminance_standard_deviation"] < limits["flat_luminance_standard_deviation"]
        and features["gradient_mean"] < limits["flat_gradient_mean"]
    ):
        return False
    if (
        features["luminance_minimum"] < limits["dark_luminance_threshold"]
        and features["luminance_standard_deviation"] < limits["dark_luminance_standard_deviation"]
    ):
        return False
    if features["warmth_mean"] > limits["maximum_warmth_mean"]:
        return False
    return True


def make_dihedral_variants(fragment: numpy.ndarray) -> list[numpy.ndarray]:
    """Return the eight dihedral symmetry variants of a fragment array.

    The variant order is identity, horizontal flip, vertical flip, 180-degree rotation,
    90-degree counterclockwise rotation, 270-degree counterclockwise rotation, transpose,
    and anti-transpose.

    Args:
        fragment (numpy.ndarray): Fragment array with shape `(height, width, 3)`.

    Returns:
        list[numpy.ndarray]: Eight contiguous fragment arrays.
    """
    variants = [
        fragment,
        fragment[:, ::-1],
        fragment[::-1, :],
        fragment[::-1, ::-1],
        numpy.rot90(fragment, 1),
        numpy.rot90(fragment, 3),
        fragment.transpose(1, 0, 2),
        numpy.rot90(fragment, 2).transpose(1, 0, 2),
    ]
    result = [numpy.ascontiguousarray(variant) for variant in variants]
    return result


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
        spacing (int): Minimum absolute distance on the horizontal or vertical axis between positions.

    Returns:
        list[tuple[int, int]]: Sampled positions. May contain fewer than `count` positions.
    """
    if maximum_x_position < minimum_x_position or maximum_y_position < minimum_y_position:
        return []
    if count <= 0 or spacing <= 0:
        return []

    minimum_x_position = int(minimum_x_position)
    maximum_x_position = int(maximum_x_position)
    minimum_y_position = int(minimum_y_position)
    maximum_y_position = int(maximum_y_position)
    target_count = int(count)
    spacing_value = int(spacing)
    positions: list[tuple[int, int]] = []
    attempts = 0
    maximum_attempts = max(target_count * 400, 2000)

    while len(positions) < target_count and attempts < maximum_attempts:
        attempts += 1
        x_position = int(random_generator.integers(minimum_x_position, maximum_x_position + 1))
        y_position = int(random_generator.integers(minimum_y_position, maximum_y_position + 1))
        too_close = False
        for previous_x_position, previous_y_position in positions:
            if (
                abs(x_position - previous_x_position) < spacing_value
                and abs(y_position - previous_y_position) < spacing_value
            ):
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

    width = int(maximum_x_position) - int(minimum_x_position) + 1
    height = int(maximum_y_position) - int(minimum_y_position) + 1
    target_count = min(int(count), width * height)
    result: list[tuple[int, int]] = []
    seen: set[tuple[int, int]] = set()
    current_spacing = max(1, int(spacing))

    while len(result) < target_count and current_spacing >= 1:
        needed = target_count - len(result)
        extra = sample_spread_positions(
            random_generator,
            minimum_x_position,
            maximum_x_position,
            minimum_y_position,
            maximum_y_position,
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
        x_position = int(random_generator.integers(int(minimum_x_position), int(maximum_x_position) + 1))
        y_position = int(random_generator.integers(int(minimum_y_position), int(maximum_y_position) + 1))
        position = (x_position, y_position)
        if position not in seen:
            seen.add(position)
            result.append(position)
    return result


def build_preview_sheet(
    fragments: typing.Sequence[numpy.ndarray],
    patches_per_row: int,
    preview_scale: int,
    gap_pixels: int = 4,
    background_value: int = 24,
) -> numpy.ndarray:
    """Build an upscaled preview sheet of fragments with nearest-neighbor scaling.

    Args:
        fragments (typing.Sequence[numpy.ndarray]): RGB fragment arrays with `uint8` values.
        patches_per_row (int): Number of fragments per sheet row.
        preview_scale (int): Integer scaling factor for each fragment.
        gap_pixels (int): Gap size in pixels between fragments.
        background_value (int): Background gray value.

    Returns:
        numpy.ndarray: Preview sheet array with shape `(height, width, 3)`.

    Raises:
        ValueError: If `patches_per_row` or `preview_scale` is not positive.
    """
    columns = int(patches_per_row)
    scale = int(preview_scale)
    if columns < 1:
        raise ValueError("patches_per_row must be a positive integer")
    if scale < 1:
        raise ValueError("preview_scale must be a positive integer")

    gap = max(0, int(gap_pixels))
    background = int(background_value)
    if len(fragments) == 0:
        return numpy.full((gap * 2, gap * 2, 3), background, dtype=numpy.uint8)

    fragment_height = int(fragments[0].shape[0])
    fragment_width = int(fragments[0].shape[1])
    cell_height = fragment_height * scale
    cell_width = fragment_width * scale
    rows = max(1, math.ceil(len(fragments) / columns))
    canvas_height = gap + rows * (cell_height + gap)
    canvas_width = gap + columns * (cell_width + gap)
    canvas = numpy.full((canvas_height, canvas_width, 3), background, dtype=numpy.uint8)

    for index, fragment in enumerate(fragments):
        row_index = index // columns
        column_index = index % columns
        y_position = gap + row_index * (cell_height + gap)
        x_position = gap + column_index * (cell_width + gap)
        image = Image.fromarray(fragment, mode="RGB")
        resized = image.resize((cell_width, cell_height), Image.Resampling.NEAREST)
        canvas[y_position : y_position + cell_height, x_position : x_position + cell_width] = numpy.asarray(resized)
    return canvas


def save_fragment_image(fragment: numpy.ndarray, location: typing.Any, compress_level: int = 3) -> None:
    """Save an RGB fragment array as a PNG image.

    Args:
        fragment (numpy.ndarray): RGB fragment array with `uint8` values.
        location (typing.Any): Output path.
        compress_level (int): PNG compression level in the range 0 through 9.
    """
    level = max(0, min(9, int(compress_level)))
    image = Image.fromarray(numpy.asarray(fragment, dtype=numpy.uint8), mode="RGB")
    image.save(str(location), format="PNG", optimize=False, compress_level=level)
