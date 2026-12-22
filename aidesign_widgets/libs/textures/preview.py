"""Preview sheet building helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import math
import typing

import numpy
from PIL import Image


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
