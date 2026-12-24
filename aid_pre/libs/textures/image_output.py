"""Fragment image output helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import pathlib
import typing

import numpy
from PIL import Image


def save_fragment_image(
    fragment: numpy.ndarray,
    location: typing.Union[str, pathlib.Path],
    compress_level: int = 3,
) -> None:
    """Save an RGB fragment array as a PNG image.

    Args:
        fragment (numpy.ndarray): RGB fragment array with `uint8` values.
        location (typing.Union[str, pathlib.Path]): Output path.
        compress_level (int): PNG compression level in the range 0 through 9.
    """
    level = max(0, min(9, int(compress_level)))
    image = Image.fromarray(numpy.asarray(fragment, dtype=numpy.uint8), mode="RGB")
    image.save(str(location), format="PNG", optimize=False, compress_level=level)
