"""Fragment augmentation primitives."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import numpy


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
