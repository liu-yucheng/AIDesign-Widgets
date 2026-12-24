"""Numeric clamping helpers."""

# Copyright 2022-2026 Yucheng Liu. Under the AGPL 3.0 License.
# AGPL 3.0 License: https://www.gnu.org/licenses/agpl-3.0.txt .

import typing


def clamp_float(value: typing.Any, bound_one: typing.Any, bound_two: typing.Any) -> float:
    """Clamp a value to the range between two float bounds.

    Args:
        value (typing.Any): Input value.
        bound_one (typing.Any): First bound.
        bound_two (typing.Any): Second bound.

    Returns:
        float: Clamped float value.
    """
    input_value = float(value)
    first_bound = float(bound_one)
    second_bound = float(bound_two)
    floor = min(first_bound, second_bound)
    ceiling = max(first_bound, second_bound)
    result = min(max(input_value, floor), ceiling)
    return result


def clamp_int(value: typing.Any, bound_one: typing.Any, bound_two: typing.Any) -> int:
    """Clamp a value to the range between two integer bounds.

    Args:
        value (typing.Any): Input value.
        bound_one (typing.Any): First bound.
        bound_two (typing.Any): Second bound.

    Returns:
        int: Clamped integer value.
    """
    input_value = int(value)
    first_bound = int(bound_one)
    second_bound = int(bound_two)
    floor = min(first_bound, second_bound)
    ceiling = max(first_bound, second_bound)
    result = min(max(input_value, floor), ceiling)
    return result
